/* U6.Compagno: la scheda della compagnia (PROGETTO_F5.md 6.2, proposta 19), dalla pagina Personaggi e dalla colonna
   della Mappa (index.php carica questo file e pagine/personaggi.css; app.js la apre con un clic sul nome di un membro,
   come il nome nella vista della compagnia del gioco apre la sua vista del personaggio, party_view.cpp:164-168).
   In testa la vista del personaggio del gioco (views/actor_view.cpp: 136x96, il ritratto 56x64 a (0, 8), il nome
   centrato a y 0, a x 80 le righe «FOR:», «DES:», «INT:», «Magia», «Salute», «Liv/Esp» della traduzione,
   scummvm_extra.po, e in basso i quattro pulsanti 387 384 386 388), poi salute e magia, il peso indossato e portato
   (la riga «E:» «I:» dell'inventario, inventory_view.cpp:246-272, in pietre), gli oggetti indossati per posto e i
   reagenti. I dati vengono da api.php?azione=vivo: lo stato e il campo 'scheda' (scheda_compagnia(): peso, indossati,
   reagenti, stato come nomi); dove lo stato non porta un valore la scheda scrive «n.d.». Si aggiorna da se' all'evento u6:vivo di cielo.js.
     U6.Compagno.apri(n, opzioni)   apre la scheda del membro n (numero d'attore); opzioni: vivo (la risposta di
                                    api.php?azione=vivo, se la pagina ce l'ha gia'), da (l'elemento a cui ridare il
                                    fuoco, o una funzione che lo trova), ritratto(n, stato) -> url o null (un ritratto personale), mappa(membro)
                                    (centra la carta: c'e' sulla Mappa), personaggio(n) (apre la scheda del PNG: c'e'
                                    nei Personaggi; senza, un collegamento a personaggi.php#png=N)
     U6.Compagno.membri(vivo)       i membri della compagnia di una risposta (la scheda, o lo stato senza scheda)
     U6.Compagno.nomeOggetto(obj, quanti)   il nome italiano (dati/nomi_oggetti.json, singolare o plurale) */
(function () {
  'use strict';

  var U6 = window.U6, el = U6.el, esc = U6.esc;

  // la tessera di un oggetto (il fotogramma 0: BASETILE dell'originale) per quelli che si indossano e per i reagenti;
  // le tessere stanno in assets/u6/tessere.png, 64 per riga
  var TESSERA = { 1: 512, 2: 513, 3: 514, 4: 515, 5: 516, 6: 517, 7: 518, 8: 519, 9: 520, 10: 521, 11: 522, 12: 523,
    13: 524, 14: 525, 15: 526, 16: 527, 17: 528, 18: 529, 19: 530, 20: 531, 21: 532, 22: 533, 23: 534, 24: 535, 25: 536,
    26: 537, 27: 538, 28: 539, 33: 544, 34: 545, 35: 546, 36: 547, 37: 548, 38: 549, 39: 550, 40: 551, 41: 552, 42: 553,
    43: 554, 44: 555, 45: 556, 46: 557, 47: 558, 48: 559, 49: 560, 50: 561, 54: 565, 57: 568, 65: 576, 66: 577, 67: 578,
    68: 579, 69: 580, 70: 581, 71: 582, 72: 583, 74: 592, 75: 593, 76: 594, 78: 596, 79: 597, 80: 598, 81: 599, 82: 600,
    83: 601, 88: 608, 90: 610, 91: 612, 100: 624, 101: 625, 102: 626, 103: 627, 104: 628, 105: 629, 109: 633, 113: 637,
    114: 638, 124: 652, 126: 654, 137: 669, 158: 697, 203: 793, 204: 794, 256: 893, 257: 894, 258: 895 };
  // i posti della bambola dell'inventario (scheda_compagnia() di api.php, dalla tabella readiable_objects del motore)
  var POSTI = [['testa', 'Testa'], ['collo', 'Collo'], ['corpo', 'Corpo'], ['braccia', 'Mani'], ['dita', 'Dita'], ['piedi', 'Piedi']];
  var MASCHERA = [[1, 'avvelenato'], [2, 'addormentato'], [4, 'paralizzato'], [8, 'protetto'], [16, 'invisibile'],
    [32, 'ammaliato'], [64, 'maledetto']];
  var REAGENTI = [65, 66, 67, 68, 69, 70, 71, 72];
  var ND = 'n.d.';
  // nella vista del personaggio un valore che manca e' «--»: le righe a x 80 hanno sette caratteri (136 - 80 = 56)
  var ND_VISTA = '--';
  // la vista del personaggio: 136x96, il nome a 8 pixel per carattere (display_name)
  var VISTA = 136, CARATTERE = 8;
  // i pulsanti della vista (ActorView::add_command_icons, a y 80): freccia a sinistra, compagnia, inventario, freccia a destra
  var PULSANTI = [[387, 'prima', 'Il compagno prima'], [384, 'compagnia', 'Torna alla compagnia'],
    [386, 'inventario', 'Gli oggetti indossati'], [388, 'dopo', 'Il compagno dopo']];

  var dati = null, immagini = {}, vivo = null, aperta = null, dialogo = null, disegnato = null;

  function intero(v) { return typeof v === 'number' && isFinite(v) ? Math.round(v) : null; }
  function nd(v, vuoto) { return v === null || v === undefined ? vuoto || ND : String(v); }
  function ndv(v) { return nd(v, ND_VISTA); }

  function carica() {
    if (!dati) {
      dati = Promise.all([U6.dati('nomi_oggetti').catch(function () { return {}; }), U6.dati('album').catch(function () { return []; })])
        .then(function (r) {
          var album = {};
          (Array.isArray(r[1]) ? r[1] : []).forEach(function (v) { if (v && typeof v.id === 'number') album[v.id] = v; });
          return { nomi: r[0] || {}, album: album };
        });
    }
    return dati;
  }
  // Le tessere degli oggetti: dal foglio ridotto icone.png, poi dal foglio degli sprite della Mappa (sprite.png con
  // dati/sprite.json), e solo per quelle che nessuno dei due ha dal foglio intero tessere.png (COMPONENTI.md: il foglio
  // intero lo carica solo Personaggi, per una figura che nei fogli ridotti non c'e'). fogli: {icone, sprite, mappa
  // (foglio[tessera] = [colonna, riga]), tessere}
  var fogli = null, foglioIntero = null;
  function immagine(src) {
    return new Promise(function (ok) {
      var i = new Image();
      i.onload = function () { ok(i); };
      i.onerror = function () { ok(null); };
      i.src = src;
    });
  }
  function caricaFogli() {
    if (!fogli) {
      fogli = Promise.all([immagine(U6.immagine('icone')), immagine(U6.immagine('sprite')),
        U6.dati('sprite').catch(function () { return null; })]).then(function (r) {
        return { icone: r[0], sprite: r[1], mappa: r[2] && r[2].foglio || {}, lato: r[2] && +r[2].lato || 16, tessere: null };
      });
    }
    return fogli;
  }
  function inRidotti(t, f) { return !!(U6.icone()[t] && f.icone) || !!(f.mappa[t] && f.sprite); }
  // i fogli, con quello intero se una delle tessere non sta in quelli ridotti
  function fogliPer(tessere) {
    return caricaFogli().then(function (f) {
      if (f.tessere || tessere.every(function (t) { return inRidotti(t, f); })) return f;
      if (!foglioIntero) foglioIntero = immagine('assets/u6/tessere.png');
      return foglioIntero.then(function (i) { f.tessere = i; return f; });
    });
  }
  // una tessera come immagine (data:), disegnata una volta; null se non si trova
  function tessera(t, f) {
    if (immagini[t]) return immagini[t];
    if (!f) return null;
    var pos = U6.icone()[t], img = null, x = 0, y = 0;
    if (pos && f.icone) { img = f.icone; x = pos[0]; y = pos[1]; } else if (f.mappa[t] && f.sprite) {
      img = f.sprite; x = f.mappa[t][0] * f.lato; y = f.mappa[t][1] * f.lato;
    } else if (f.tessere) { img = f.tessere; x = (t % 64) * 16; y = Math.floor(t / 64) * 16; }
    if (!img) return null;
    var c = document.createElement('canvas');
    c.width = 16; c.height = 16;
    try {
      c.getContext('2d').drawImage(img, x, y, 16, 16, 0, 0, 16, 16);
      immagini[t] = c.toDataURL('image/png');
    } catch (e) { return null; }
    return immagini[t];
  }

  var nomiCaricati = {};
  function nomeOggetto(obj, quanti) {
    var n = nomiCaricati[obj];
    if (!n) return 'oggetto n. ' + obj;
    return Array.isArray(n) ? (quanti > 1 ? n[1] || n[0] : n[0]) : String(n);
  }

  // i membri di una risposta di api.php?azione=vivo: quelli della scheda; senza scheda (un api.php di prima) quelli
  // dello stato, senza peso, indossati e reagenti
  function membri(r) {
    if (r && r.scheda && Array.isArray(r.scheda.membri)) return r.scheda.membri;
    var st = r && (r.stato || r);
    return (st && Array.isArray(st.compagnia) ? st.compagnia : []).map(function (c) {
      var m = { n: c.n, nome: c.nome, stato: intero(c.stato), stati: null, peso: null, indossati: null, reagenti: null };
      ['liv', 'pf', 'pfmax', 'esp', 'pm', 'pmmax', 'for', 'des', 'int', 'obj'].forEach(function (k) { m[k] = intero(c[k]); });
      if (m.stato !== null) m.stati = MASCHERA.filter(function (x) { return m.stato & x[0]; }).map(function (x) { return x[1]; });
      return m;
    });
  }
  function statoDi(r) { return r && r.stato ? r.stato : null; }

  // il ritratto: l'Avatar ha quello scelto alla creazione (vivo.json 'ritratto', 0-11), gli altri quello dell'album
  function ritratto(m, d, opzioni) {
    var st = statoDi(vivo);
    if (opzioni && typeof opzioni.ritratto === 'function') {
      var p = opzioni.ritratto(m.n, st);
      if (p) return p;
    }
    if (m.n === 1) return st && typeof st.ritratto === 'number' ? 'assets/u6/ritratti/avatar-' + st.ritratto + '.png' : null;
    var v = d.album[m.n];
    return v && v.ritratto && v.ritratto_n ? 'assets/u6/ritratti/' + String(v.ritratto_n).padStart(3, '0') + '.png' : null;
  }

  // la salute nei colori della vista della compagnia: avvelenato, o sotto 10 (party_view.cpp; Actor::get_hp_text_color)
  function salute(m) {
    var veleno = (m.stati || []).indexOf('avvelenato') >= 0;
    return veleno ? 'veleno' : m.pf !== null && m.pf < 10 ? 'critica' : '';
  }

  // --- la vista del personaggio del gioco ----------------------------------------------------------------------------
  function riga(y, html) { return '<span class="riga-attore" style="--y:' + y + '">' + html + '</span>'; }
  function vistaAttore(m, d, img, opzioni) {
    var nome = String(m.nome || (m.n === 1 ? 'Avatar' : '?')).slice(0, Math.floor(VISTA / CARATTERE));
    var src = ritratto(m, d, opzioni), s = salute(m);
    var pf = m.pf === null ? ND_VISTA : String(m.pf).padStart(3, ' ');
    var detto = nome + ': FOR ' + nd(m.for) + ', DES ' + nd(m.des) + ', INT ' + nd(m.int) + ', magia ' + nd(m.pm) + ' su ' +
      nd(m.pmmax) + ', salute ' + nd(m.pf) + ' su ' + nd(m.pfmax) + ', livello ' + nd(m.liv) + ', esperienza ' + nd(m.esp);
    var figura = src ? '<img class="ritratto-attore" src="' + esc(src) + '" width="56" height="64" alt="">' :
      '<span class="ritratto-attore senza-ritratto"></span>';
    return '<div class="attore">' +
      '<div class="vista-attore" role="img" aria-label="' + esc(detto) + '">' + figura +
      '<span class="nome-attore" style="--nx:' + Math.max(0, Math.floor((VISTA - nome.length * CARATTERE) / 2)) + '">' + esc(nome) + '</span>' +
      riga(16, 'FOR:<span class="valore-attore">' + esc(ndv(m.for)) + '</span>') +
      riga(24, 'DES:<span class="valore-attore">' + esc(ndv(m.des)) + '</span>') +
      riga(32, 'INT:' + esc(ndv(m.int))) +
      riga(48, 'Magia') + riga(56, esc(ndv(m.pm) + '/' + ndv(m.pmmax))) +
      riga(64, 'Salute') +
      riga(72, '<span class="pf-attore"' + (s ? ' data-salute="' + s + '"' : '') + '>' + esc(pf) + '</span>/' + esc(ndv(m.pfmax))) +
      riga(80, 'Liv/Esp') + riga(88, esc(ndv(m.liv) + '/' + ndv(m.esp))) +
      '</div>' +
      PULSANTI.map(function (p, i) {
        return '<button type="button" class="pulsante-attore" style="--x:' + 16 * i + '" data-attore="' + p[1] + '" title="' + esc(p[2]) +
          '" aria-label="' + esc(p[2]) + '">' + U6.tesseraHtml(p[0], 1) + '</button>';
      }).join('') + '</div>';
  }

  // --- le sezioni ----------------------------------------------------------------------------------------------------
  function sezione(titolo, corpo, id) {
    return '<section class="sezione-compagno"' + (id ? ' id="' + id + '" tabindex="-1"' : '') + '><h3>' + esc(titolo) + '</h3>' + corpo + '</section>';
  }
  function barra(nome, n, max, classe) {
    var ok = n !== null && max !== null && max > 0, pc = ok ? Math.max(0, Math.min(100, Math.round(100 * n / max))) : 0;
    return '<div class="barra-compagno' + (classe ? ' ' + classe : '') + '"><span class="nome-barra">' + esc(nome) + '</span>' +
      '<div class="barra-fiamma piccola" role="progressbar" aria-valuenow="' + pc + '" aria-valuemin="0" aria-valuemax="100" aria-label="' +
      esc(nome) + '" aria-valuetext="' + esc(nd(n) + ' su ' + nd(max)) + '"><span style="--pieno:' + pc + '"></span></div>' +
      '<span class="numero" aria-hidden="true">' + esc(nd(n) + '/' + nd(max)) + '</span></div>';
  }
  function testoSalute(m) {
    var s = salute(m), stati = m.stati, righe = [];
    righe.push(barra('Salute', m.pf, m.pfmax, s ? 'salute-' + s : ''));
    if (m.pmmax === 0) righe.push('<p class="nota-grigia">Non usa la magia: la magia massima viene dall\'intelligenza, e il suo corpo non ne ha.</p>');
    else {
      righe.push(barra('Magia', m.pm, m.pmmax));
      if (m.pmmax !== null && m.liv !== null) {
        righe.push('<p class="nota-grigia">La magia torna di ' + m.liv + (m.liv === 1 ? ' punto' : ' punti') + ' (il livello) a ogni ora di gioco, fino ' +
          'al massimo.</p>');
      }
    }
    if (stati === null) righe.push('<p class="nota-grigia">Stato: ' + ND + ' (lo stato del gioco non lo porta)</p>');
    else if (!stati.length) righe.push('<p>In buona salute, senza incantesimi addosso.</p>');
    else righe.push('<p class="stati-compagno">' + stati.map(function (x) { return '<span class="bollo stato-' + esc(x) + '">' + esc(x) + '</span>'; }).join(' ') + '</p>');
    if (s === 'critica') righe.push('<p class="avviso-compagno">Meno di 10 punti di salute: nel gioco il numero è rosso.</p>');
    return righe.join('');
  }
  function testoPeso(m) {
    var p = m.peso;
    if (!p) {
      return '<p class="nota-grigia">Peso: ' + ND + ' Lo stato del gioco non dice chi porta che cosa.</p>';
    }
    var riga = 'E:' + p.indossato + '/' + nd(p.massimo_indossato) + 'p I:' + p.portato + '/' + nd(p.massimo) + 'p';
    var troppo = p.massimo !== null && p.portato_esatto > p.massimo;
    return '<p class="riga-pesi" aria-hidden="true">' + esc(riga) + '</p>' +
      barra('Indossato', p.indossato, p.massimo_indossato) + barra('Portato', p.portato, p.massimo, troppo ? 'salute-critica' : '') +
      '<p class="nota-grigia">In pietre, come la riga dell\'inventario del gioco: indossa ' + p.indossato + ' su ' + nd(p.massimo_indossato) +
      ' (la forza) e porta in tutto ' + p.portato + ' su ' + nd(p.massimo) + ' (la forza per due), contenitori compresi.' +
      (troppo ? ' Troppo carico: non può prendere altro.' : '') + '</p>';
  }
  function testoIndossati(m, img) {
    if (m.indossati === null) return '<p class="nota-grigia">Oggetti indossati: ' + ND + '</p>';
    var per = {};
    m.indossati.forEach(function (o) {
      var k = o.posto === 'due_mani' ? 'braccia' : POSTI.some(function (p) { return p[0] === o.posto; }) ? o.posto : 'altro';
      (per[k] = per[k] || []).push(o);
    });
    var posti = POSTI.concat(per.altro ? [['altro', 'Altro']] : []);
    return '<ul class="bambola">' + posti.map(function (p) {
      var lista = per[p[0]] || [];
      return '<li><span class="posto">' + esc(p[1]) + '</span><span class="oggetti-posto">' + (lista.length ? lista.map(function (o) {
        var t = TESSERA[o.obj], src = t !== undefined ? tessera(t, img) : null;
        return '<span class="oggetto-indossato">' + (src ? '<img class="tessera-oggetto" src="' + src + '" width="16" height="16" alt="">' :
          '<span class="tessera-oggetto vuota" aria-hidden="true"></span>') + esc(nomeOggetto(o.obj, 1)) +
          (o.posto === 'due_mani' ? ' <span class="spento">(a due mani)</span>' : '') + '</span>';
      }).join('') : '<span class="spento">niente</span>') + '</span></li>';
    }).join('') + '</ul>';
  }
  function testoReagenti(m, img) {
    if (m.reagenti === null || m.reagenti === undefined) return '<p class="nota-grigia">Reagenti: ' + ND + '</p>';
    var voci = REAGENTI.filter(function (o) { return +m.reagenti[o] > 0; });
    if (!voci.length) return '<p>Non porta reagenti.</p>';
    return '<ul class="reagenti-compagno">' + voci.map(function (o) {
      var q = +m.reagenti[o], src = tessera(TESSERA[o], img);
      return '<li>' + (src ? '<img class="tessera-oggetto" src="' + src + '" width="16" height="16" alt="">' : '') +
        '<span class="numero">' + q + '</span> ' + esc(nomeOggetto(o, q)) + '</li>';
    }).join('') + '</ul>';
  }
  function notaMotore(r) {
    var parti = [];
    if (!r || !r.attivo) parti.push('Il gioco non è acceso: è l\'ultimo stato noto' + (r && r.eta != null ? ', di ' + quanto(r.eta) + ' fa' : '') + '.');
    return parti.length ? '<p class="nota-grigia nota-motore">' + parti.join(' ') + '</p>' : '';
  }
  function quanto(s) { return s < 90 ? s + ' secondi' : s < 5400 ? Math.round(s / 60) + ' minuti' : Math.round(s / 3600) + ' ore'; }

  function corpo(m, d, img, opzioni) {
    var testo = '<div class="testo-compagno"><h2 id="compagno-nome">' + esc(m.nome || 'Avatar') + '</h2>' +
      '<p class="luogo-scheda">Livello ' + esc(nd(m.liv)) + ' · esperienza ' + esc(nd(m.esp)) + '</p>' + notaMotore(vivo) + '</div>';
    var azioni = [];
    if (opzioni && typeof opzioni.mappa === 'function') azioni.push('<button type="button" data-attore="mappa">Sulla Mappa</button>');
    else {
      var st = statoDi(vivo), c = st && (st.compagnia || []).filter(function (x) { return x.n === m.n; })[0];
      if (c && c.z != null) azioni.push('<a class="mostra-mappa" href="index.php#' + c.z + '/6/' + c.x + '/' + c.y + '">sulla Mappa</a>');
    }
    if (m.n !== 1 && d.album[m.n]) {
      azioni.push(opzioni && typeof opzioni.personaggio === 'function' ? '<button type="button" data-attore="personaggio">La sua scheda</button>' :
        '<a href="personaggi.php#png=' + m.n + '">la sua scheda nei Personaggi</a>');
    }
    return '<div class="testa-compagno">' + vistaAttore(m, d, img, opzioni) + testo + '</div>' +
      sezione('Salute e magia', testoSalute(m)) +
      sezione('Il peso', testoPeso(m)) +
      sezione('Indossati', testoIndossati(m, img), 'compagno-indossati') +
      sezione('Reagenti', testoReagenti(m, img)) +
      (azioni.length ? '<p class="azioni-compagno">' + azioni.join(' ') + '</p>' : '');
  }

  // --- il dialogo ----------------------------------------------------------------------------------------------------
  function preparaDialogo() {
    if (dialogo) return dialogo;
    dialogo = el('scheda-compagno');
    if (!dialogo) {
      dialogo = document.createElement('dialog');
      dialogo.id = 'scheda-compagno';
      dialogo.className = 'scheda-compagno';
      dialogo.setAttribute('aria-labelledby', 'compagno-nome');
      dialogo.innerHTML = '<form method="dialog"><div class="corpo-compagno" aria-live="off"></div>' +
        '<p class="pulsanti"><button value="chiudi">Chiudi</button></p></form>';
      document.body.appendChild(dialogo);
    }
    dialogo.addEventListener('click', function (e) {
      var b = e.target.closest('[data-attore]');
      if (!b || !aperta) return;
      var k = b.dataset.attore, lista = membri(vivo), i = lista.map(function (x) { return x.n; }).indexOf(aperta.n);
      if (k === 'prima' || k === 'dopo') {
        if (lista.length < 2) return;
        var j = i < 0 ? 0 : (i + (k === 'dopo' ? 1 : -1) + lista.length) % lista.length;
        aperta.n = lista[j].n;
        disegna(k);
      } else if (k === 'compagnia') {
        dialogo.close();
      } else if (k === 'inventario') {
        var s = el('compagno-indossati');
        if (s) { s.scrollIntoView({ block: 'start' }); s.focus(); }
      } else if (k === 'mappa' && aperta.opzioni && aperta.opzioni.mappa) {
        var m = statoDi(vivo) && (statoDi(vivo).compagnia || []).filter(function (x) { return x.n === aperta.n; })[0];
        dialogo.close();
        if (m) aperta.opzioni.mappa(m);
      } else if (k === 'personaggio' && aperta.opzioni && aperta.opzioni.personaggio) {
        var n = aperta.n, f = aperta.opzioni.personaggio;
        dialogo.close();
        f(n);
      }
    });
    dialogo.addEventListener('close', function () {
      var da = aperta && aperta.opzioni && aperta.opzioni.da;
      if (typeof da === 'function') da = da();
      aperta = null;
      if (da && da.isConnected && da.getClientRects().length) da.focus();
    });
    return dialogo;
  }

  // disegna la scheda aperta; fuoco: 'nome' (all'apertura), 'prima'/'dopo' (resta sulla freccia premuta), o niente
  // (un aggiornamento: il fuoco resta dov'era, se c'e' ancora)
  function disegna(fuoco) {
    if (!aperta || !dialogo) return Promise.resolve();
    var mio = aperta;
    var lista = membri(vivo), m = lista.filter(function (x) { return x.n === aperta.n; })[0];
    var servono = m ? (m.indossati || []).map(function (o) { return TESSERA[o.obj]; }).concat(REAGENTI.filter(function (o) {
      return m.reagenti && +m.reagenti[o] > 0; }).map(function (o) { return TESSERA[o]; })).filter(function (t) { return t !== undefined; }) : [];
    return Promise.all([carica(), fogliPer(servono)]).then(function (r) {
      if (aperta !== mio) return;
      var d = r[0], img = r[1];
      Object.keys(d.nomi).forEach(function (k) { nomiCaricati[k] = d.nomi[k]; });
      lista = membri(vivo);
      m = lista.filter(function (x) { return x.n === aperta.n; })[0];
      var box = dialogo.querySelector('.corpo-compagno'), form = dialogo.querySelector('form'), su = form.scrollTop;
      var att = document.activeElement, sel = att && box.contains(att) && att.dataset && att.dataset.attore ? att.dataset.attore : null;
      var html = !vivo ? '<h2 id="compagno-nome">La compagnia</h2><p>Nessuno stato del gioco: la scheda si riempie quando ' +
        'il gioco è acceso.</p>' :
        !m ? '<h2 id="compagno-nome">Non è nella compagnia</h2><p>Nell\'ultimo stato del gioco questo personaggio non viaggia ' +
        'con voi.</p>' : corpo(m, d, img, aperta.opzioni);
      // uno stato che non cambia niente (sulla Mappa ne arriva uno ogni secondo e mezzo) non tocca la scheda
      if (!fuoco && html === disegnato) return;
      box.innerHTML = html;
      disegnato = html;
      if (fuoco === 'nome') {
        form.scrollTop = 0;
        var h = el('compagno-nome');
        if (h) { h.setAttribute('tabindex', '-1'); h.focus(); }
      } else {
        form.scrollTop = su;
        var k = fuoco || sel, b = k ? box.querySelector('[data-attore="' + k + '"]') : null;
        if (b) b.focus();
      }
    });
  }

  function apri(n, opzioni) {
    preparaDialogo();
    aperta = { n: +n, opzioni: opzioni || {} };
    if (opzioni && opzioni.vivo) vivo = opzioni.vivo;
    var d = dialogo, mio = aperta;
    var mostra = function () {
      if (aperta !== mio) return;
      if (!d.open) d.showModal();
      return disegna('nome');
    };
    // lo stato piu' recente: quello della pagina subito, poi quello del server
    if (vivo) mostra();
    return U6.api('vivo').then(function (r) {
      if (r && r.stato && !r.riprova) vivo = r;
      if (aperta !== mio) return;
      if (!d.open) return mostra();
      return disegna();
    }, function () { if (!d.open) return mostra(); });
  }

  document.addEventListener('u6:vivo', function (e) {
    if (!e.detail || !e.detail.stato) return;
    vivo = e.detail;
    if (aperta && dialogo && dialogo.open) disegna();
  });

  U6.Compagno = { apri: apri, membri: membri, nomeOggetto: nomeOggetto, carica: carica,
    aggiorna: function (r) { if (r && r.stato) { vivo = r; if (aperta && dialogo && dialogo.open) disegna(); } } };
}());

/* Personaggi: l'album dei PNG (PROGETTO_F5.md 5 bis.1; la pagina e' personaggi.php, il disegno pagine/personaggi.css).
   Dati del gioco da dati/ (album.json di strumenti/genera_album.py, personaggi.json con le agende, catalogo.json,
   luoghi.json) e della partita da api.php?azione=personaggi (inc/api_personaggi.php): conosciuti, compagni, altari
   meditati, flag di dialogo dell'ultimo stato, primi incontri, passi, spunte e schermate. Gli appunti del Quaderno da
   api.php?azione=appunti; i ritratti personali, se c'e' il loro dialogo (assets/ritratti.js, U6.Ritratti), da
   api.php?azione=ritratti.
   Il livello di spoiler (D19): chi non si e' incontrato e' una sagoma (lo sprite spento in grigio 08/16) col nome
   «???» e il luogo in chiaro, e non si apre; con «Tutto» si vede e si apre ogni figurina (i non incontrati col retino
   della carta, come il muro dei ritratti degli Annali). Delle missioni si vedono i passi compiuti, e con «Tutto» anche
   quelli da fare; il filtro «qualcosa da dirvi» non c'e' con «Nessuno».
   F5.6B: il registro delle conversazioni (proposta 21; api.php?azione=conversazioni, conversazione, parole): nella
   scheda di un personaggio il riquadro «Conversazioni» (quante, quante domande, le parole chieste e quelle lette
   evidenziate e mai chieste, l'elenco col testo, la ricerca) e la vista «Conversazioni» della partita, cercabile; la
   compagnia di adesso in cima, con la scheda della compagnia (U6.Compagno, qui sopra). Le conversazioni sono cio' che
   il giocatore ha letto: non dipendono dallo spoiler.
   F6.2: «Ti ha parlato di…» (il mondo si accorge di te, PROGETTO_F6.md §3.3): nella scheda le reazioni che quel
   personaggio ti ha detto (dati/reazioni.json; sentite secondo il cronista, api.php?azione=reazioni, o secondo i flag
   dell'ultimo stato), con la battuta e quando; con «Tutto» anche quelle che non hai ancora sentito, col riassunto e senza
   la battuta. I bit «già detto» non contano in «Che cosa sai di…»: genera_album.py li toglie dall'album.
   F6.6 (PROGETTO_F6.md §3.8, D35 a): la sezione «Bottega» nella scheda di chi vende o compra (dati/botteghe.json, con
   U6.Botteghe di comune.js): l'insegna, le ore al banco e «adesso» all'ora della partita, il listino
   corto e il collegamento al libro «Botteghe» del Manuale; quanto si e' speso li' (il libro mastro:
   api.php?azione=conteggi, oro_speso per PNG). Lo spoiler per voce come nel Manuale. */
(function () {
  'use strict';

  var U6 = window.U6, el = U6.el, esc = U6.esc;
  // questo file e' anche della Mappa, per U6.Compagno: l'album c'e' solo nella pagina Personaggi
  if (!el('pagina-personaggi')) return;

  // la vista del ritratto del gioco (views/portrait_view.cpp): 136x96, il ritratto 56x64 al centro, il nome a y 80
  // centrato con caratteri larghi 8 (display_name: (136 - strlen * 8) / 2)
  var VISTA = 136, CARATTERE = 8, PER_RIGA = Math.floor(VISTA / CARATTERE);
  var CASTELLO = 'Castello di Lord British', GARGOYLE = 'Terra dei Gargoyle', SOTTERRANEI = 'Sotterranei';
  // come genera_album.py: il recinto del fossato del castello, che vale prima delle zone
  var RECINTO = { x0: 281, y0: 336, x1: 333, y1: 391, z: 0 };
  // come CITTA, ZONA_CITTA e ZONA_LUOGO del cronista (valori 'en' di luoghi.json)
  var CITTA_EN = ['Britain', 'Trinsic', 'Yew', 'Minoc', 'Moonglow', 'Jhelom', 'Skara Brae', 'New Magincia',
    "Buc's Den", 'Cove', 'Paws', "Serpent's Hold"];
  var ZONA_CITTA = 80, ZONA_LUOGO = 20;
  // le barre in cima (5 bis.1): gli abitanti con un nome (2-187), i gargoyle, gli altari dei santuari, i cameo
  var ABITANTI = intervallo(2, 187), GARGOYLE_ID = intervallo(164, 177), ALTARI = intervallo(192, 199);
  var CAMEO = [110, 10, 158];
  var SEMPRE_NOTI = [2, 3, 4];      // Dupre, Shamino e Iolo: nella compagnia dall'inizio
  var GUARDIA = 202;                // le guardie parlano da attori temporanei: il loro bit non si legge
  // nomi che sono anche parole comuni: negli appunti valgono solo come tag, non nel testo
  var SOLO_TAG = { 172: 1, 173: 1, 174: 1, 175: 1 };
  var LIVELLI = ['Superficie', 'Sotterranei, livello 1', 'Sotterranei, livello 2', 'Sotterranei, livello 3',
    'Sotterranei, livello 4', 'Terra dei Gargoyle'];
  // i tipi di lavoro delle agende, come la Mappa (assets/app.js, da u6_actor.cpp get_worktype_string)
  var LAVORI = {
    0: 'è immobile', 12: 'pascola', 14: 'è immobile', 15: 'fa la guardia', 16: 'fa la guardia', 17: 'sta di vedetta',
    0x86: 'è in cammino', 0x87: 'sta in piedi', 0x88: 'sta in piedi', 0x89: 'sta in piedi', 0x8a: 'sta in piedi',
    0x8b: 'fa la ronda', 0x8c: 'fa la ronda', 0x8d: 'va avanti e indietro', 0x8e: 'va avanti e indietro',
    0x8f: 'gironzola', 0x90: 'lavora', 0x91: 'dorme', 0x92: 'siede', 0x93: 'mangia', 0x94: 'lavora nei campi',
    0x95: 'suona', 0x96: 'chiacchiera', 0x98: 'suona la campana', 0x99: 'attacca briga', 0x9a: 'dà la caccia ai topi',
    0x9b: 'attacca la compagnia'
  };
  var NOMI_SPOILER = ['Nessuno', 'Prudente', 'Tutto'];
  // la finestra della mappa del gioco: 11x11 tessere intorno all'Avatar (map_window.cpp)
  var RAGGIO_VISTA = 5;
  var SCHERMATE_MAX = 12;
  // onda 3 (sito.md difetto 10): cinque grigi della tavolozza per luminosita' (1b 19 17 14 0f), come una statua: con due
  // soli la figura era una macchia uguale per tutti; adesso si riconoscono testa, vesti e portamento, non i colori
  var GRIGI = [[48, 0x45], [84, 0x65], [128, 0x86], [184, 0xba], [256, 0xff]];
  var SEGNO_FATTO = '<span class="segno segno-fatto" aria-hidden="true">☥</span><span class="nascosto">Compiuto: </span>';
  var SEGNO_DA_FARE = '<span class="segno segno-da-fare" aria-hidden="true"><span class="casella-vuota"></span></span>' +
    '<span class="nascosto">Da fare: </span>';

  var album = [], perId = {}, png = {}, catalogo = { quest: [] }, luoghi = [], cittaOrdine = [];
  var missioniDi = {}, questPerId = {}, dialogoId = {};
  var stato = null, noti = {}, incontro = {}, fatti = {}, flag = null, meditati = {};
  var appunti = [], personali = {}, fogli = {}, sprite = {};
  var partitaScelta = null, caricamento = 0, pronta = false, aperta = null, apertoDa = null, ultimaRisposta = null;
  var ritrattoPremuto = null;
  // F5.6B: le conversazioni. riepilogo: per_png di api.php?azione=conversazioni (npc -> {conversazioni, domande, prima,
  // ultima}); mai: npc -> quante parole viste e mai chieste (azione parole senza npc). convScheda: il riquadro della
  // scheda aperta {npc, q, lista, parole, aperte}; reg: la vista Conversazioni {attiva, q, npc, pagina, voci, totale}
  var riepilogo = null, mai = {}, convScheda = null, vivo = null;
  // F6.2: le reazioni di dati/reazioni.json per PNG (in ordine di file) e quelle sentite nella partita: id -> {reale,
  // gioco} dalla cronaca (api.php?azione=reazioni), o {} se lo dicono solo i flag dell'ultimo stato
  var reazioniDi = {}, sentite = {};
  // F6.6: le botteghe (dati/botteghe.json intero, e per PNG), il foglio degli sprite per le insegne che icone.png non ha,
  // e la spesa per PNG della partita dal libro mastro (null: nessun dato)
  var bottDati = null, bottegheDi = {}, spriteBott = null, spesoPng = null, spesoDi = null;
  var VOCI_SCHEDA = 6;
  var reg = { attiva: 'album', q: '', npc: '', pagina: 1, voci: [], totale: 0, caricata: null, aperte: {} };
  var testi = {};                 // id -> la conversazione intera (azione conversazione), per non chiederla due volte
  var scelta = {
    ordine: valida(U6.leggi('personaggi.ordine', 'citta'), ['citta', 'incontro', 'nome'], 'citta'),
    mostra: 'tutti', compagni: false, daDirti: false, maiChieste: false, cerca: '',
    ritratti: valida(U6.leggi('personaggi.ritratti', 'originali'), ['originali', 'personali'], 'originali')
  };
  var pagina = el('pagina-personaggi');
  var conArchivio = !!(pagina && pagina.dataset.archivio);

  function intervallo(a, b) { var r = []; for (var i = a; i <= b; i++) r.push(i); return r; }
  function valida(v, ammessi, di) { return ammessi.indexOf(v) >= 0 ? v : di; }
  function tre(n) { return String(n).padStart(3, '0'); }
  function livelloSpoiler() { var v = +U6.spoiler(); return v === 0 || v === 2 ? v : 1; }
  function plurale(n, uno, molti) { return n + ' ' + (n === 1 ? uno : molti); }
  function maiuscola(s) { return U6.maiuscola(String(s || '')); }

  // --- luoghi ------------------------------------------------------------------------------------------------------
  function nelCastello(x, y, z) { return z === RECINTO.z && x >= RECINTO.x0 && x <= RECINTO.x1 && y >= RECINTO.y0 && y <= RECINTO.y1; }
  function zona(x, y, z) {
    var migliore = null, dist = Infinity;
    luoghi.forEach(function (l) {
      if (l.z !== z) return;
      var d = Math.hypot(l.x - x, l.y - y) / (CITTA_EN.indexOf(l.en) >= 0 ? ZONA_CITTA : ZONA_LUOGO);
      if (d <= 1 && d < dist) { migliore = l; dist = d; }
    });
    return migliore;
  }
  // "nel Castello di Lord British", "a Britain", "alla Capanna di Iolo", o le coordinate col livello
  function dove(x, y, z) {
    if (nelCastello(x, y, z)) return 'nel ' + CASTELLO;
    var l = zona(x, y, z);
    if (l) return l.arrivo || 'a ' + l.nome;
    return 'a ' + x + ', ' + y + (z ? ' (' + (LIVELLI[z] || 'livello ' + z) + ')' : '');
  }
  // il luogo della figurina: la citta' dell'album, o "fuori citta', verso ..."
  function luogoDi(v) {
    if (v.id === 1) return '';
    if (v.id >= 189) return 'Figure del mondo';
    if (v.citta) return v.citta;
    return v.dintorni ? 'Fuori città, verso ' + v.dintorni : 'Fuori città';
  }
  // il gruppo delle barre per citta': il castello, le dodici citta', gli altri luoghi
  function gruppoCitta(v) { return v.grande_citta || v.citta === CASTELLO ? v.citta : 'Altri luoghi'; }

  // --- agenda: la regola comune U6.Agenda (comune.js), come la Mappa e il Diario (F6.0, D40) -------------------------
  // le voci nell'ordine di ora (a parita' d'ora, quello del file)
  function agenda(id) { var p = png[id]; return p ? U6.Agenda.voci(p.agenda) : []; }
  // il momento per le agende: di uno stato ({ data, ora }) o di una schermata ({ data: gioco, ora: gioco })
  function momentoDi(st) { return U6.Agenda.quando(st || null); }
  function momentoAdesso() { return momentoDi(stato && stato.stato); }
  // dove sta nel momento q ({ x, y, z, voce }; senza agenda dove lo mette il file)
  function posizione(id, q) { var p = png[id]; return p ? U6.Agenda.dove(p, q) : null; }
  function trovaPng(n) { return png[n]; }

  // --- missioni: i passi del catalogo con una condizione sui flag del PNG; e, per un passo di dialogo (con una
  // condizione sui flag di qualcuno), il PNG del primo listato della sua fonte (Anya da' il permesso che accende i
  // flag di Ariana). La fonte di un passo sugli oggetti elenca chi li da' in giro: non basta a collegarlo -----------
  function flagNellaCondizione(c, acc) {
    if (!c || typeof c !== 'object') return;
    if (c.tipo === 'flag' && typeof c.npc === 'number') acc[c.npc] = true;
    var di = c.di;
    if (Array.isArray(di)) di.forEach(function (x) { flagNellaCondizione(x, acc); });
    else if (di && typeof di === 'object') flagNellaCondizione(di, acc);
  }
  function preparaMissioni() {
    missioniDi = {};
    questPerId = {};
    (catalogo.quest || []).forEach(function (q) {
      questPerId[q.id] = q;
      (q.passi || []).forEach(function (p) {
        var chi = {};
        flagNellaCondizione(p.condizione, chi);
        var primo = /([AB]\d{3}_[A-Za-z_]+)\.u6s/.exec(String(p.fonte || ''));
        if (Object.keys(chi).length && primo && dialogoId[primo[1]]) chi[dialogoId[primo[1]]] = true;
        Object.keys(chi).forEach(function (n) {
          var m = missioniDi[n] = missioniDi[n] || [];
          var voce = m.filter(function (x) { return x.quest === q.id; })[0];
          if (!voce) m.push(voce = { quest: q.id, passi: [] });
          voce.passi.push(p.id);
        });
      });
    });
  }
  function fatto(quest, passo) { return fatti[quest + '/' + passo] || null; }
  // i passi compiuti davvero e quelli chiusi da un'altra strada (onda 3: non contano come compiuti)
  function passiFatti(q) { return q.passi.filter(function (p) { var f = fatto(q.id, p.id); return f && !f.escluso; }).length; }
  function passiEsclusi(q) { return q.passi.filter(function (p) { var f = fatto(q.id, p.id); return f && f.escluso; }).length; }
  // ha qualcosa da dirvi: un suo passo non ancora compiuto in una missione cominciata e non finita
  function qualcosaDaDire(id) {
    return (missioniDi[id] || []).some(function (m) {
      var q = questPerId[m.quest], n = passiFatti(q);
      return n > 0 && n < q.passi.length - passiEsclusi(q) && m.passi.some(function (p) { return !fatto(q.id, p); });
    });
  }

  // --- chi si conosce ------------------------------------------------------------------------------------------------
  function bitAcceso(n, b) { return !!(flag && n < flag.length && (flag[n] >> b) & 1); }
  function calcolaNoti() {
    noti = {};
    meditati = {};
    flag = stato && Array.isArray(stato.flag) ? stato.flag : null;
    SEMPRE_NOTI.forEach(function (n) { noti[n] = true; });
    noti[GUARDIA] = true;
    if (stato) {
      (stato.conosciuti || []).concat(stato.compagni || []).forEach(function (n) { noti[n] = true; });
      (stato.meditati || []).forEach(function (n) { noti[n] = true; meditati[n] = true; });
    }
    album.forEach(function (v) { if (bitAcceso(v.id, 0)) noti[v.id] = true; });
    // F5.6B: chi ha una conversazione nel registro l'avete conosciuto (anche se il suo dialogo non accende il bit 0)
    if (riepilogo) Object.keys(riepilogo).forEach(function (n) { if (perId[n]) noti[n] = true; });
    incontro = {};
    if (stato) {
      (stato.incontri || []).forEach(function (e) {
        incontro[e.n] = { tipo: 'evento', reale: e.reale, gioco: e.gioco, arrivo: e.arrivo, x: e.x, y: e.y, z: e.z };
      });
      (stato.caricati || []).forEach(function (e) { if (!incontro[e.n]) incontro[e.n] = { tipo: 'caricato', reale: e.reale, gioco: e.gioco }; });
    }
    fatti = {};
    if (stato) {
      (stato.passi || []).forEach(function (p) { fatti[p.quest + '/' + p.passo] = { reale: p.reale, escluso: +p.escluso === 1 }; });
      (stato.spunte || []).forEach(function (s) { if (!fatti[s.chiave]) fatti[s.chiave] = { reale: s.reale, manuale: true }; });
    }
  }
  function conosciuto(id) { return id === 1 || !!noti[id]; }
  // i bit di dialogo scoperti: per gli altari il bit 0 e' la meditazione, che l'ottavo altare spegne (vale la memoria)
  function bitScoperti(v) {
    return (v.bit || []).filter(function (b) { return b === 0 && meditati[v.id] ? true : bitAcceso(v.id, b); });
  }
  // F6.2: le reazioni sentite. Il cronista le ricorda anche dopo che un bit del karma si e' rispento; i flag dell'ultimo
  // stato le danno anche a una partita che il cronista della F6.2 non ha ancora visto (due reazioni sullo stesso bit,
  // R09 e R10 di Anya, si distinguono con 'solo_se', come nel cronista)
  function calcolaSentite(r) {
    sentite = {};
    ((r && Array.isArray(r.reazioni)) ? r.reazioni : []).forEach(function (x) { if (x && x.id) sentite[x.id] = x; });
    Object.keys(reazioniDi).forEach(function (n) {
      reazioniDi[n].forEach(function (x) {
        if (sentite[x.id] || !bitAcceso(x.npc, x.bit)) return;
        if ((x.solo_se || []).every(function (c) { return bitAcceso(c.npc, c.bit) === !!c.acceso; })) sentite[x.id] = {};
      });
    });
  }

  // --- sprite: la tessera da icone.png (se c'e') o da tessere.png, disegnata una volta in un'immagine data: -------------
  function carica(src) {
    return new Promise(function (ok) {
      var i = new Image();
      i.onload = function () { ok(i); };
      i.onerror = function () { ok(null); };
      i.src = src;
    });
  }
  function preparaSprite() {
    var icone = U6.icone(), servono = {};
    album.forEach(function (v) { if (v.sprite !== null && v.sprite !== undefined) servono[v.sprite] = true; });
    var fuori = Object.keys(servono).some(function (n) { return !icone[n]; });
    return Promise.all([carica(U6.immagine('icone')), fuori ? carica('assets/u6/tessere.png') : null]).then(function (r) {
      fogli = { icone: r[0], tessere: r[1] };
    });
  }
  function immagineSprite(n, spento) {
    var k = n + (spento ? 's' : 'c');
    if (sprite[k] !== undefined) return sprite[k];
    var pos = U6.icone()[n], foglio = pos ? fogli.icone : fogli.tessere;
    if (!foglio) return (sprite[k] = null);
    var sx = pos ? pos[0] : (n % 64) * 16, sy = pos ? pos[1] : Math.floor(n / 64) * 16;
    var c = document.createElement('canvas');
    c.width = 16;
    c.height = 16;
    var g = c.getContext('2d');
    try {
      g.drawImage(foglio, sx, sy, 16, 16, 0, 0, 16, 16);
      if (spento) {
        var d = g.getImageData(0, 0, 16, 16), p = d.data;
        for (var i = 0; i < p.length; i += 4) {
          if (!p[i + 3]) continue;
          var luce = 0.299 * p[i] + 0.587 * p[i + 1] + 0.114 * p[i + 2], j = 0;
          while (luce >= GRIGI[j][0] && j < GRIGI.length - 1) j++;
          p[i] = p[i + 1] = p[i + 2] = GRIGI[j][1]; p[i + 3] = 255;
        }
        g.putImageData(d, 0, 0);
      }
      sprite[k] = c.toDataURL('image/png');
    } catch (e) { sprite[k] = null; }
    return sprite[k];
  }

  // --- ritratti ----------------------------------------------------------------------------------------------------
  function chiaveRitratto(v) {
    if (v.id === 1) return stato && stato.avatar && typeof stato.avatar.ritratto === 'number' ? 'avatar-' + stato.avatar.ritratto : null;
    return v.ritratto && v.ritratto_n ? 'png-' + tre(v.ritratto_n) : null;
  }
  function ritrattoOriginale(v) {
    if (v.id === 1) {
      var k = stato && stato.avatar && typeof stato.avatar.ritratto === 'number' ? stato.avatar.ritratto : null;
      return k === null ? null : 'assets/u6/ritratti/avatar-' + k + '.png';
    }
    return v.ritratto && v.ritratto_n ? 'assets/u6/ritratti/' + tre(v.ritratto_n) + '.png' : null;
  }
  // il ritratto personale di una chiave, se c'e' ed e' attivo (e se il suo indirizzo e' del sito o un'immagine data:)
  function personale(chiave) {
    var r = chiave && personali[chiave];
    return r && r.attivo && r.url ? r.url : null;
  }
  function ritrattoMostrato(v) {
    var p = scelta.ritratti === 'personali' ? personale(chiaveRitratto(v)) : null;
    return p || ritrattoOriginale(v);
  }
  // l'elenco di api.php?azione=ritratti (inc/api_ritratti.php): {ritratti: [{chiave, caricato, attivo, stato, motivo,
  // immagine}]}; l'immagine e' un indirizzo di api.php (il file sta in privato/appunti/ritratti, negato al browser)
  function leggiPersonali(r) {
    personali = {};
    (r && Array.isArray(r.ritratti) ? r.ritratti : []).forEach(function (x) {
      if (!x || typeof x.chiave !== 'string' || !/^(png-\d{3}|avatar-\d{1,2})$/.test(x.chiave)) return;
      var url = typeof x.immagine === 'string' && /^api\.php\?[\w=&%.-]+$/.test(x.immagine) ? x.immagine : null;
      personali[x.chiave] = { attivo: !!x.attivo, url: url, caricato: x.caricato || null,
        stato: typeof x.stato === 'string' ? x.stato : null, motivo: typeof x.motivo === 'string' ? x.motivo : null };
    });
    var qualcuno = Object.keys(personali).some(function (k) { return personali[k].url && personali[k].attivo; });
    el('gruppo-ritratti').hidden = !qualcuno;
    if (!qualcuno && scelta.ritratti === 'personali') scelta.ritratti = 'originali';
    statoScelte('scelta-ritratti', 'ritratti', scelta.ritratti);
  }
  function conRitratti() { return !!(U6.Ritratti && typeof U6.Ritratti.apri === 'function'); }
  function caricaPersonali() {
    if (!conRitratti()) return Promise.resolve();
    var elenco = typeof U6.Ritratti.elenco === 'function' ? U6.Ritratti.elenco() : U6.api('ritratti');
    return Promise.resolve(elenco).then(leggiPersonali, function () { leggiPersonali(null); });
  }

  // --- la figurina ---------------------------------------------------------------------------------------------------
  // le righe del nome, al piu' 17 caratteri l'una, ognuna centrata come display_name a un pixel di gioco intero
  function righeNome(nome) {
    var parole = String(nome).split(' '), righe = [], riga = '';
    parole.forEach(function (p) {
      if (riga && (riga + ' ' + p).length > PER_RIGA) { righe.push(riga); riga = p; } else riga = riga ? riga + ' ' + p : p;
    });
    if (riga) righe.push(riga);
    return righe.map(function (r) {
      return '<span class="riga-nome" style="--nx:' + Math.max(0, Math.floor((VISTA - r.length * CARATTERE) / 2)) + '">' + esc(r) + '</span>';
    });
  }
  // la vista del ritratto: il ritratto (o la sagoma) e il nome; 'spenta' = non ancora incontrato
  function vista(v, visibile, noto) {
    var src = visibile ? ritrattoMostrato(v) : null, righe = righeNome(visibile ? v.nome : '???');
    var dentro;
    if (src) {
      // chi non si e' incontrato, mostrato con lo spoiler «Tutto»: il ritratto sotto il retino della carta
      dentro = '<img class="ritratto-vista" src="' + esc(src) + '" width="56" height="64" alt="">' +
        (noto ? '' : '<span class="retino" aria-hidden="true"></span>');
    } else {
      var s = v.sprite !== null && v.sprite !== undefined ? immagineSprite(v.sprite, !noto) : null;
      dentro = '<span class="ritratto-vista sagoma">' + (s ? '<img class="sprite" src="' + s + '" width="16" height="16" alt="">' :
        U6.tesseraHtml(385, 1)) + '</span>';
    }
    return '<span class="vista' + (noto ? '' : ' ignota') + '" style="--righe:' + righe.length + '">' + dentro +
      '<span class="nome-vista">' + righe.join('') + '</span></span>';
  }
  // sotto la vista: nell'ordine per citta' niente (lo dice il titolo del gruppo), in quello d'incontro quando, se no dove
  function didascalia(v, noto) {
    if (v.id === 1) return 'l\'Avatar';
    if (scelta.ordine === 'citta') return '';
    if (scelta.ordine === 'incontro' && noto) return quandoBreve(v.id);
    return luogoDi(v);
  }
  // quando ci si e' conosciuti, in breve (la didascalia nell'ordine d'incontro)
  function quandoBreve(id) {
    if (SEMPRE_NOTI.indexOf(id) >= 0) return 'dall\'inizio';
    var i = incontro[id];
    if (i && i.gioco) return U6.dataGioco(String(i.gioco).split(' ')[0]);
    if (i && i.tipo === 'caricato') return 'da un salvataggio';
    if (meditati[id]) return 'meditazione';
    if (stato && (stato.compagni || []).indexOf(id) >= 0) return 'in compagnia';
    return id >= 189 ? '' : 'prima del diario';
  }
  function figurina(v) {
    var noto = conosciuto(v.id), tutto = livelloSpoiler() === 2, visibile = noto || tutto;
    var did = didascalia(v, noto), luogo = luogoDi(v);
    var etichetta = (visibile ? v.nome : 'Un personaggio che non avete ancora incontrato') + (luogo ? ', ' + luogo : '') +
      (visibile && !noto ? ': non ancora incontrato' : '');
    var corpo = vista(v, visibile, noto) + (did ? '<span class="didascalia">' + esc(did) + '</span>' : '');
    if (!visibile) {
      return '<li class="voce-album ignota"><div class="figurina" role="img" aria-label="' + esc(etichetta) + '">' + corpo + '</div></li>';
    }
    return '<li class="voce-album' + (noto ? '' : ' ignota') + '"><button type="button" class="figurina" data-id="' + v.id +
      '" aria-haspopup="dialog" aria-label="' + esc(etichetta) + '">' + corpo + '</button></li>';
  }

  // --- barre in cima -------------------------------------------------------------------------------------------------
  function barra(nome, n, tot, grande) {
    var pc = tot ? Math.round(100 * n / tot) : 0, testo = n + ' su ' + tot;
    return '<div class="barra-album' + (grande ? ' grande' : '') + '"><span class="nome-barra">' + esc(nome) + '</span>' +
      '<div class="barra-fiamma' + (grande ? '' : ' piccola') + '" role="progressbar" aria-valuenow="' + pc + '" aria-valuemin="0" aria-valuemax="100"' +
      ' aria-valuetext="' + esc(testo) + '" aria-label="' + esc(nome) + '"><span style="--pieno:' + pc + '"></span></div>' +
      '<span class="numero conto-barra" aria-hidden="true">' + n + '/' + tot + '</span></div>';
  }
  function conta(ids) { return ids.filter(conosciuto).length; }
  // Onda 3 (campo.md 5): i gargoyle come popolo sono la seconda meta' della storia. Con «Nessuno» e «Prudente» la loro
  // barra, la loro terra (e l'uscita di Hythloth, dove sta il primo) e le loro sagome non ci sono finche' la partita non
  // ne ha conosciuto uno o non e' scesa nella Terra dei Gargoyle; con «Tutto» c'e' tutto
  function gargoyleSvelati() {
    if (livelloSpoiler() === 2 || GARGOYLE_ID.some(conosciuto)) return true;
    if (stato && stato.stato && +stato.stato.z === 5) return true;
    if (stato && (stato.incontri || []).some(function (i) { return +i.z === 5; })) return true;
    return !!stato && (stato.passi || []).some(function (p) { return p.quest === 'terra_gargoyle' && p.passo === 'terra' && !+p.escluso; });
  }
  function coperto(v) {
    return !!v && !conosciuto(v.id) && !gargoyleSvelati() && (GARGOYLE_ID.indexOf(v.id) >= 0 || /Gargoyle|Hythloth/.test(luogoDi(v)));
  }
  // i nomi dei cameo nella nota, solo di chi si vede (lo spoiler: chi non si e' incontrato non si nomina)
  var NOMI_CAMEO = { 110: 'Dr. Cat', 10: 'Chuckles', 158: 'Monsieur Loubet' };
  function nomiCameo() {
    var visti = CAMEO.filter(function (n) { return conosciuto(n) || livelloSpoiler() === 2; }).map(function (n) { return NOMI_CAMEO[n]; });
    var elenco = visti.length > 1 ? visti.slice(0, -1).join(', ') + ' e ' + visti[visti.length - 1] : visti.join('');
    return visti.length === CAMEO.length ? ': ' + elenco : visti.length ? ' (fra loro ' + elenco + ')' : '';
  }
  function disegnaBarre() {
    var abitanti = ABITANTI.filter(function (n) { return perId[n] && !coperto(perId[n]); }), svelati = gargoyleSvelati();
    var compagni = album.filter(function (v) { return v.compagno && !coperto(v); }).map(function (v) { return v.id; });
    var perCitta = {};
    abitanti.forEach(function (n) {
      var g = gruppoCitta(perId[n]);
      (perCitta[g] = perCitta[g] || []).push(n);
    });
    var nomi = [CASTELLO].concat(cittaOrdine).concat(['Altri luoghi']).filter(function (g) { return perCitta[g]; });
    el('barre').innerHTML = '<h2 id="titolo-barre">Chi avete conosciuto</h2>' +
      barra('Abitanti di Britannia', conta(abitanti), abitanti.length, true) +
      '<div class="barre-gruppi">' +
      barra('Compagni', conta(compagni), compagni.length) +
      (svelati ? barra('Gargoyle', conta(GARGOYLE_ID), GARGOYLE_ID.length) : '') +
      barra('Altari dei santuari', conta(ALTARI), ALTARI.length) +
      barra('Cameo', conta(CAMEO), CAMEO.length) + '</div>' +
      '<h3 class="titolo-citta">Per città</h3><div class="barre-citta">' +
      nomi.map(function (g) { return barra(g, conta(perCitta[g]), perCitta[g].length); }).join('') + '</div>' +
      '<p class="nota-grigia nota-barre">Dupre, Shamino e Iolo viaggiano con voi dall\'inizio; gli altri si contano quando ' +
      'il diario vede il primo incontro (o chi entra nella compagnia). Gli altari contano la meditazione; i cameo sono ' +
      'le comparse di chi faceva i giochi alla Origin' + nomiCameo() + '.</p>';
    el('barre').setAttribute('aria-busy', 'false');
  }

  // --- l'album -------------------------------------------------------------------------------------------------------
  function passaFiltri(v) {
    var noto = conosciuto(v.id), tutto = livelloSpoiler() === 2;
    if (coperto(v)) return false;
    if (scelta.mostra === 'noti' && !noto) return false;
    if (scelta.mostra === 'ignoti' && noto) return false;
    if (scelta.compagni && !v.compagno) return false;
    if (scelta.daDirti && livelloSpoiler() > 0 && (!noto || !qualcosaDaDire(v.id))) return false;
    if (scelta.maiChieste && !(mai[v.id] > 0)) return false;
    if (scelta.cerca) {
      var q = U6.normalizza(scelta.cerca.trim());
      var testo = U6.normalizza(((noto || tutto) ? v.nome + ' ' : '') + luogoDi(v));
      if (testo.indexOf(q) < 0) return false;
    }
    return true;
  }
  // l'ordine d'incontro: i tre compagni dell'inizio, chi si conosceva prima del diario, poi per data, poi chi si conosce
  // senza una data (compagni senza riga d'incontro, altari, figure del mondo), e in fondo chi non si conosce
  function chiaveIncontro(v) {
    if (SEMPRE_NOTI.indexOf(v.id) >= 0) return '0' + tre(v.id);
    if (!conosciuto(v.id)) return '9' + tre(v.id);
    var i = incontro[v.id];
    if (i && i.reale) return '2' + i.reale + tre(v.id);
    return quandoBreve(v.id) === 'prima del diario' ? '1' + tre(v.id) : '3' + tre(v.id);
  }
  function confrontaNome(a, b) {
    var na = conosciuto(a.id) || livelloSpoiler() === 2, nb = conosciuto(b.id) || livelloSpoiler() === 2;
    if (na !== nb) return na ? -1 : 1;
    // chi non si vede non si ordina per il nome che non si vede: per luogo e numero
    if (!na) return luogoDi(a).localeCompare(luogoDi(b), 'it') || a.id - b.id;
    return a.nome.localeCompare(b.nome, 'it') || a.id - b.id;
  }
  function gruppi(voci) {
    if (scelta.ordine === 'incontro') {
      return [{ titolo: 'In ordine d\'incontro', voci: voci.slice().sort(function (a, b) {
        var ka = chiaveIncontro(a), kb = chiaveIncontro(b);
        return ka < kb ? -1 : ka > kb ? 1 : 0;
      }) }];
    }
    if (scelta.ordine === 'nome') return [{ titolo: 'In ordine di nome', voci: voci.slice().sort(confrontaNome) }];
    var perG = {};
    voci.forEach(function (v) { (perG[luogoDi(v)] = perG[luogoDi(v)] || []).push(v); });
    var fissi = [CASTELLO].concat(cittaOrdine);
    var altri = Object.keys(perG).filter(function (g) {
      return fissi.indexOf(g) < 0 && g !== GARGOYLE && g !== SOTTERRANEI && g !== 'Figure del mondo' && g.indexOf('Fuori città') !== 0;
    }).sort(function (a, b) { return a.localeCompare(b, 'it'); });
    var fuori = Object.keys(perG).filter(function (g) { return g.indexOf('Fuori città') === 0; }).sort();
    return fissi.concat(altri, [GARGOYLE, SOTTERRANEI], fuori, ['Figure del mondo'])
      .filter(function (g) { return perG[g]; })
      .map(function (g) { return { titolo: g, voci: perG[g].sort(function (a, b) { return a.id - b.id; }) }; });
  }
  function disegnaAlbum() {
    if (!pronta) return;
    var voci = album.filter(passaFiltri);
    var avatar = { id: 1, nome: stato && stato.avatar && stato.avatar.nome ? stato.avatar.nome : 'Avatar', ritratto: false, sprite: 1785 };
    var html = '';
    if (!scelta.daDirti && !scelta.maiChieste && scelta.mostra !== 'ignoti' && !scelta.compagni && !scelta.cerca) {
      html += '<section class="gruppo-album gruppo-avatar" aria-label="L\'Avatar"><ul class="figurine">' + figurina(avatar) + '</ul></section>';
    }
    var gs = gruppi(voci);
    html += gs.map(function (g) {
      var noti = g.voci.filter(function (v) { return conosciuto(v.id); }).length;
      return '<section class="gruppo-album"><h3 class="titolo-gruppo">' + esc(g.titolo) + ' <span class="numero spento">' + noti + '/' +
        g.voci.length + '</span></h3><ul class="figurine">' + g.voci.map(figurina).join('') + '</ul></section>';
    }).join('');
    if (!gs.length) html += '<p class="vuoto">Nessun personaggio con queste scelte.</p>';
    // ridisegnando, il fuoco resta sulla figurina che l'aveva
    var att = document.activeElement, id = att && att.classList && att.classList.contains('figurina') ? att.dataset.id : null;
    el('album').innerHTML = html;
    el('album').setAttribute('aria-busy', 'false');
    var b = id ? el('album').querySelector('.figurina[data-id="' + id + '"]') : null;
    if (b) b.focus();
  }

  function scriviSpoiler() {
    var l = livelloSpoiler();
    el('livello-spoiler').innerHTML = 'Livello di spoiler: <strong>' + NOMI_SPOILER[l] + '</strong>. ' + [
      'Chi non avete incontrato è una sagoma col suo luogo; delle missioni si vedono solo i passi compiuti.',
      'Chi non avete incontrato è una sagoma col suo luogo; delle missioni si vedono i passi compiuti, e «qualcosa da dirvi» ' +
        'segna chi conta per una missione cominciata, senza dire perché.',
      'Si vede ogni personaggio, anche chi non avete incontrato (col retino), con ogni passo delle missioni.'][l];
    el('riga-da-dirti').hidden = l === 0;
    // con «Nessuno» il filtro non c'e': non puo' restare acceso senza la casella per spegnerlo (l'album sarebbe vuoto)
    if (l === 0 && scelta.daDirti) {
      scelta.daDirti = false;
      el('da-dirti').checked = false;
    }
  }

  // --- la scheda -----------------------------------------------------------------------------------------------------
  function sezione(titolo, corpo, classe) {
    return '<section class="sezione-scheda' + (classe ? ' ' + classe : '') + '"><h3>' + esc(titolo) + '</h3>' + corpo + '</section>';
  }
  // dove ci si e' conosciuti, con la regola del resto della scheda: prima il recinto del castello (per il cronista e'
  // Britain), poi la zona che dice il diario; fuori da ogni zona niente, come il diario (non le coordinate)
  function luogoIncontro(i) {
    var ok = [i.x, i.y, i.z].every(function (c) { return typeof c === 'number'; });
    if (ok && nelCastello(i.x, i.y, i.z)) return 'nel ' + CASTELLO;
    var l = ok ? zona(i.x, i.y, i.z) : null;
    if (l) return l.arrivo || 'a ' + l.nome;
    return typeof i.arrivo === 'string' ? i.arrivo : '';
  }
  function testoIncontro(v) {
    if (v.id === 1) return '';
    if (!conosciuto(v.id)) return '<p>Non vi siete ancora incontrati.</p>';
    if (SEMPRE_NOTI.indexOf(v.id) >= 0) return '<p>Viaggia con voi dall\'inizio: era con Lord British al vostro arrivo.</p>';
    if (v.id === GUARDIA) return '<p>Le guardie sono in ogni città: si parla con loro fin dal primo giorno.</p>';
    var i = incontro[v.id];
    if (i && i.tipo === 'evento') {
      var dov = luogoIncontro(i);
      return '<p>Vi siete conosciuti ' + esc(dov) + (dov ? ' ' : '') + 'il ' +
        esc(U6.dataGioco(String(i.gioco || '').split(' ')[0], String(i.gioco || '').split(' ')[1])) + '.</p>' +
        '<p class="nota-grigia">Nella vita reale: ' + esc(U6.dataReale(i.reale)) + '.</p>';
    }
    if (i && i.tipo === 'caricato') {
      return '<p>Vi conoscevate già nel salvataggio che avete caricato' + (i.gioco ? ' (il diario l\'ha visto il ' +
        esc(U6.dataGioco(String(i.gioco).split(' ')[0])) + ')' : '') + '.</p>' +
        (i.reale ? '<p class="nota-grigia">Nella vita reale: ' + esc(U6.dataReale(i.reale)) + '.</p>' : '');
    }
    if (stato && (stato.compagni || []).indexOf(v.id) >= 0) return '<p>Ha viaggiato nella vostra compagnia.</p>';
    if (ALTARI.indexOf(v.id) >= 0) return '<p>Avete meditato al suo altare.</p>';
    if (v.id >= 189) return '<p>Ci avete già parlato: lo dice il segno che il suo dialogo ha lasciato nel gioco (il diario scrive una riga d\'incontro ' +
      'solo per gli abitanti).</p>';
    return '<p>Vi conoscevate già quando il diario ha cominciato questa partita.</p>';
  }
  function testoAgenda(v) {
    var voci = agenda(v.id);
    if (!voci.length) {
      var p = png[v.id];
      if (!p) return '<p class="nota-grigia">Non ha un\'agenda: non è un abitante del mondo come gli altri.</p>';
      return '<p>Resta sempre ' + esc(dove(p.x, p.y, p.z)) + ' · ' + pulsanteMappa(v.id, null, null, p.x, p.y, p.z) + '</p>';
    }
    // la voce di adesso: una voce legata a un giorno vale solo quel giorno, e a un'ora senza voce si resta dove si e'
    // (puo' valere una voce di ieri)
    var q = momentoAdesso(), conGiorno = U6.Agenda.conGiorno(voci);
    var attuale = q.ora === null ? null : U6.Agenda.voce(voci, q.ora, q.settimana);
    var lista = '<ul class="agenda">' + voci.map(function (a) {
      var adesso = attuale === a, giorno = '';
      if (a[1]) giorno = 'solo ' + U6.Agenda.giorno(a[1]);
      return '<li' + (adesso ? ' class="adesso"' : '') + '><span class="ora-agenda numero">' + String(a[0]).padStart(2, '0') + ':00</span>' +
        '<span class="cosa-agenda">' + esc(maiuscola(LAVORI[a[2]] || 'è qui')) + ' ' + esc(dove(a[3], a[4], a[5])) +
        (giorno ? ' <span class="nota-grigia">(' + esc(giorno) + ')</span>' : '') +
        (adesso ? ' <strong class="adesso-agenda">(adesso)</strong>' : '') + ' · ' +
        pulsanteMappa(v.id, a[0], a[1] || null, a[3], a[4], a[5]) + '</span></li>';
    }).join('') + '</ul>';
    var note = [];
    if (q.ora !== null) {
      note.push('«Adesso» è l\'ora dell\'ultimo stato che il diario ha visto: le ' + String(q.ora).padStart(2, '0') +
        (conGiorno ? ', ' + U6.Agenda.giorno(q.settimana) : '') + '.');
    }
    // la regola, per chi ha voci legate a un giorno (senza l'ora, niente «adesso»: il giorno che non si sa non conta)
    if (conGiorno) note.push(U6.Agenda.spiega(q.ora === null ? { senzaStato: q.senzaStato, settimanaNota: true } : q));
    return lista + note.map(function (t) { return '<p class="nota-grigia">' + esc(t) + '</p>'; }).join('') + testoCompagnia(v, q);
  }
  // chi gli tiene chiusa la bottega secondo l'agenda (Taynith da Dr Cat): le ore della settimana,
  // e se adesso e' cosi'
  function testoCompagnia(v, q) {
    var s = U6.Agenda.settimanaCompagnia(v.id, trovaPng);
    if (!s) return '';
    var c = s.c, nome = conosciuto(c.con) || livelloSpoiler() === 2 ? c.nome : c.anonimo;
    var adesso = q.ora !== null && U6.Agenda.compagnia(v.id, q, trovaPng);
    return '<p class="nota-grigia compagnia-agenda">' + esc('Secondo l\'agenda ' + nome + ' gli sta vicino ' + U6.Agenda.testoOre(s.ore) +
      ', e allora ' + c.chiude + (adesso ? ': adesso è così' : '') + '.') + '</p>';
  }
  // --- la bottega (F6.6) ------------------------------------------------------------------------------------------------
  // una missione ('quest/passo', o 'quest': basta un suo passo) compiuta nella partita
  function fattoMissione(m) {
    m = String(m || '');
    if (m.indexOf('/') >= 0) return !!fatti[m];
    return Object.keys(fatti).some(function (k) { return k.indexOf(m + '/') === 0; });
  }
  // la sezione «Bottega»: l'insegna e la citta', le ore al banco e «adesso» (la
  // compagnia di Dr Cat la dice gia' «Dove e quando»), le prime voci del listino come la tabella della scheda, la spesa,
  // il listino completo nel Manuale. '' se lo spoiler nasconde la bottega
  function testoBottega(v) {
    var b = bottegheDi[v.id], l = livelloSpoiler();
    if (!b) return '';
    var vista = U6.Botteghe.vista(b, l, conosciuto, fattoMissione);
    if (vista === 'nascosta') return '';
    var ins = U6.Botteghe.insegna(b, bottDati), q = momentoAdesso(), p = png[v.id] || null;
    // chi viaggia (gli zingari, Mandrake: il banco cambia citta' con l'agenda) ha le citta' e il giro della settimana
    var s = U6.Botteghe.settimana(b, p, trovaPng), giro = U6.Botteghe.giro(b, p, trovaPng, luoghi, s);
    var viaggia = U6.Botteghe.viaggia(giro), citta = U6.Botteghe.citta(b, giro);
    var html = '<div class="testa-bottega-scheda"><span class="insegna-scheda">' +
      U6.Botteghe.tesseraHtml(b, bottDati, 1, spriteBott) + '</span><div><p class="insegna-nome">' + esc(b.mestiere ? maiuscola(String(b.mestiere)) : ins.nome) + '</p>' +
      '<p>' + esc((citta.length > 1 ? citta.slice(0, -1).join(', ') + ' e ' + citta[citta.length - 1] : citta[0] || '') + (b.luogo ? ', ' + b.luogo : '')) +
      '. Al banco ' + esc(U6.Botteghe.testoOre(s)) + '.' + (viaggia ? ' Viaggia ' + esc(U6.Botteghe.testoGiro(giro)) + '.' : '') + '</p></div></div>';
    var a = q.ora !== null ? U6.Botteghe.adesso(b, p, q, trovaPng) : null;
    if (a) {
      var t = U6.Botteghe.testoStato(a, !!a.compagnia && !(conosciuto(a.compagnia.con) || l === 2));
      html += '<p>Adesso (le ' + String(q.ora).padStart(2, '0') + ':00' + (U6.Botteghe.colGiorno(b, p, trovaPng) ? ' del ' + q.settimana + 'º giorno della settimana' : '') +
        '): ' + esc(t) + '.</p>';
    }
    var vv = U6.Botteghe.voci(b, l, fattoMissione), prime = vv.voci.slice(0, VOCI_SCHEDA), altre = vv.voci.length - prime.length;
    var conCompra = prime.some(function (x) { return x.v.tipo === 'compra'; });
    if (prime.length) {
      html += '<div class="foglio-listino-scheda"><table class="tabella-scheda listino-scheda"><caption class="nascosto">Il listino, in monete d\'oro</caption><thead><tr>' +
        '<th scope="col">Voce</th><th scope="col" class="numero">Prezzo</th>' + (conCompra ? '<th scope="col" class="numero">Compra a</th>' : '') +
        '</tr></thead><tbody>' + prime.map(function (x) {
          var c = x.modo === 'nome' ? '—' : U6.Botteghe.cifra(x.v), compra = x.v.tipo === 'compra';
          return '<tr' + (x.modo === 'nome' ? ' class="solo-nome"' : '') + '><td>' + esc(U6.Botteghe.cosa(x.v)) + '</td><td class="numero" data-colonna="Prezzo">' +
            (compra ? '' : esc(c)) + '</td>' + (conCompra ? '<td class="numero" data-colonna="Compra a">' + (compra ? esc(c) : '') + '</td>' : '') + '</tr>';
        }).join('') + '</tbody></table></div>';
    }
    var resto = [];
    if (altre > 0) resto.push(altre === 1 ? 'un\'altra voce' : 'altre ' + altre + ' voci');
    if (vv.nascoste) resto.push(vv.nascoste === 1 ? 'una voce che si scopre più avanti' : vv.nascoste + ' voci che si scoprono più avanti');
    html += '<p class="nota-grigia">' + (resto.length ? maiuscola(resto.join(' e ')) + ': ' : '') +
      '<a href="manuale.php#n' + v.id + '">' + (resto.length ? 'il' : 'Il') + ' listino completo, con le note, nel Manuale</a>.</p>';
    if (spesoPng && spesoPng[v.id] > 0) {
      html += '<p>Avete speso qui ' + esc(U6.Botteghe.monete(spesoPng[v.id])) + ' <span class="nota-grigia">(il libro mastro di ScummVM)</span>.</p>';
    }
    return html;
  }
  // la spesa per PNG della partita (il libro mastro: lo scrive il cronista dagli scambi del registro del gioco). Si chiede a ogni lettura della partita; la scheda si ridisegna solo se cambia
  function caricaSpesa() {
    var n = stato && stato.partita;
    if (!n) { spesoPng = null; spesoDi = null; return; }
    U6.api('conteggi', null, { partita: n, metriche: 'oro_speso' }).then(function (c) {
      if (!stato || stato.partita !== n) return;
      var m = null;
      if (c && !c.errore && c.tabella) {
        m = {};
        (c.metriche && c.metriche.oro_speso || []).forEach(function (x) {
          if (/^\d+$/.test(String(x.k1))) m[x.k1] = (m[x.k1] || 0) + (+x.somma || 0);
        });
      }
      var impronta = n + ':' + JSON.stringify(m);
      if (impronta === spesoDi) return;
      spesoPng = m;
      spesoDi = impronta;
      ridisegnaScheda();
    }, function () { /* niente libro mastro: la scheda resta com'e' */ });
  }
  // la Mappa centrata dove sta a quell'ora (l'indirizzo #livello/zoom/x/y; ora e png sono per la Mappa della F5.4; giorno,
  // per una voce legata a un giorno della settimana, perche' la Mappa scelga l'agenda di quel giorno)
  function pulsanteMappa(id, ora, giorno, x, y, z) {
    var titolo = ora !== null ? 'Mostra sulla Mappa dove sta alle ' + String(ora).padStart(2, '0') + ':00' +
      (giorno ? ' del ' + giorno + 'º giorno della settimana' : '') : 'Mostra sulla Mappa';
    return '<a class="mostra-mappa" href="index.php?' + (ora !== null ? 'ora=' + ora + '&amp;' : '') + (giorno ? 'giorno=' + giorno + '&amp;' : '') +
      'png=' + id + '#' + z + '/6/' + x + '/' + y + '"' + ' title="' + esc(titolo) + '" aria-label="' + esc(titolo) + '">sulla Mappa</a>';
  }
  function testoMissioni(v) {
    var m = missioniDi[v.id] || [], l = livelloSpoiler(), tutto = l === 2, nascosti = 0;
    var blocchi = m.map(function (x) {
      var q = questPerId[x.quest], iniziata = passiFatti(q) > 0;
      if (!tutto && !iniziata) { nascosti += x.passi.length; return ''; }
      var righe = x.passi.map(function (pid) {
        var p = q.passi.filter(function (y) { return y.id === pid; })[0], f = fatto(q.id, pid);
        if (!f && !tutto) { nascosti++; return ''; }
        // onda 3: un passo chiuso da un'altra strada non e' compiuto: col suo ricordo, come nel Diario (con «Nessuno» no)
        if (f && f.escluso) {
          return l === 0 ? '' : '<li class="altra-strada"><span class="segno segno-strada" aria-hidden="true">↷</span><span class="testo-passo"><s>' +
            esc(p.testo) + '</s> Un\'altra strada' + (p.escluso_testo ? ': ' + esc(p.escluso_testo) : '.') + '</span></li>';
        }
        return '<li class="' + (f ? 'fatto' : 'da-fare') + '">' + (f ? SEGNO_FATTO : SEGNO_DA_FARE) + '<span class="testo-passo">' +
          esc(f ? p.testo : p.da_fare || p.testo) + (f && f.reale ? ' <small class="quando">' + (f.manuale ? 'segnato a mano il ' : '') + esc(U6.dataReale(f.reale)) + '</small>' : '') +
          '</span></li>';
      }).join('');
      // una missione di cui non si vede nessun suo passo non si nomina (senza «Tutto» direbbe che lo riguarda)
      if (!righe) return '';
      var n = passiFatti(q), tot = q.passi.length - passiEsclusi(q);
      return '<div class="missione-scheda"><h4>' + esc(q.titolo) + ' <span class="numero spento">' + n + '/' + tot + '</span></h4>' +
        (righe ? '<ol class="passi">' + righe + '</ol>' : '') + '</div>';
    }).join('');
    var nota = !tutto && nascosti ? '<p class="nota-grigia">' + (blocchi ? 'Altri suoi passi' : 'I suoi passi') +
      ' si vedono quando li compite, o con lo spoiler «Tutto».</p>' : '';
    if (!m.length) return '<p class="nota-grigia">Nessuna missione del diario passa da questo personaggio.</p>';
    return (blocchi || (nota ? '' : '<p class="nota-grigia">Nessun suo passo compiuto, per ora.</p>')) + nota;
  }
  function testoSapere(v) {
    // la guardia parla da attore temporaneo: il suo SETF accende il byte della guardia di quel momento, mai il 202
    // (genera_album.py, bit_accesi), quindi una barra non potrebbe salire (anche con un album.json di prima)
    if (v.id === GUARDIA) {
      return '<p class="nota-grigia">Le guardie parlano da attori temporanei: quello che il loro dialogo segna nel gioco resta ' +
        'alla guardia di quel momento, e il gioco non ne tiene un segno fisso.</p>';
    }
    var tot = (v.bit || []).length;
    if (!tot) return '<p class="nota-grigia">Il suo dialogo non lascia nessun segno nel gioco.</p>';
    if (!flag) return '<p class="nota-grigia">Il diario non ha ancora visto che cosa si sa dei dialoghi di questa partita: lo legge dallo stato ' +
      'del gioco.</p>';
    var n = bitScoperti(v).length, pc = Math.round(100 * n / tot);
    return '<div class="avanzamento"><div class="barra-fiamma" role="progressbar" aria-valuenow="' + pc + '" aria-valuemin="0" aria-valuemax="100"' +
      ' aria-valuetext="' + n + ' su ' + tot + '" aria-label="Che cosa sapete di ' + esc(v.nome) + '"><span style="--pieno:' + pc + '"></span></div>' +
      '<span class="numero" aria-hidden="true">' + n + '/' + tot + '</span></div>' +
      '<p class="nota-grigia">' + plurale(n, 'cosa scoperta', 'cose scoperte') + ' su ' + tot + ': i segni che il suo dialogo lascia nel ' +
      'gioco (il primo è l\'incontro), letti dall\'ultimo stato che il diario ha visto.</p>';
  }
  // F6.2: l'argomento di reazioni.json e' scritto per gli Annali, dopo «vi ha parlato» («della lingua dei gargoyle»);
  // sotto il titolo «Vi ha parlato di…» la voce va senza la preposizione e con l'articolo («La lingua dei gargoyle»).
  // dati_f62.py controlla che ogni argomento cominci con «di» o con una sua forma articolata
  var DI_ARTICOLATA = { "dell'": "l'", 'della ': 'la ', 'delle ': 'le ', 'dello ': 'lo ', 'degli ': 'gli ', 'dei ': 'i ',
    'del ': 'il ', 'di ': '', "d'": '' };
  function temaDi(argomento) {
    var s = String(argomento || ''), m = /^(dell'|della |delle |dello |degli |dei |del |di |d')/.exec(s);
    return maiuscola(m ? DI_ARTICOLATA[m[1]] + s.slice(m[1].length) : s);
  }
  // F6.2: «Vi ha parlato di…». Con «Nessuno» e «Prudente» solo le reazioni sentite (una non sentita non si mostra prima
  // del suo momento), e niente sezione se non ce ne sono; con «Tutto» anche le altre, col riassunto e senza la battuta.
  // Delle due reazioni sullo stesso bit (R09 e R10) resta fuori quella che non si puo' piu' sentire; con «Tutto», se
  // non ne hai sentita nessuna, la seconda sta subito sotto la prima e dice che ne sentirete una sola.
  // La nota in coda dice come si ripetono le voci che la scheda mostra, e solo quelle (non annuncia niente prima del
  // suo momento): una volta sola; il richiamo per il karma basso di nuovo se ci riparli col karma risalito (il CLEARF
  // della visita col karma a 'si_rispegne' o piu') e poi ricade; a ogni visita le voci 'sempre' (R07 di Nystul, D13 a)
  function testoReazioni(v) {
    var tutte = reazioniDi[v.id] || [], tutto = livelloSpoiler() === 2;
    var dette = tutte.filter(function (x) { return sentite[x.id]; });
    var altre = tutte.filter(function (x) { return !sentite[x.id] && !(x.alternativa && sentite[x.alternativa]); });
    if (!dette.length && !(tutto && altre.length)) return '';
    var html = dette.length ? '<ul class="reazioni-scheda">' + dette.map(function (x) {
      var q = sentite[x.id] || {}, d = String(q.gioco || '').split(' ');
      var quando = q.gioco && d.length === 2 ? 'il ' + U6.dataGioco(d[0], d[1]) : q.reale ? 'il ' + U6.dataReale(q.reale) : '';
      return '<li><strong>' + esc(temaDi(x.argomento)) + '</strong>' + (quando ? ' <span class="nota-grigia">· ' + esc(quando) + '</span>' : '') +
        (x.battuta ? '<blockquote class="presentazione">' + esc(x.battuta) + '</blockquote>' : '') + '</li>';
    }).join('') + '</ul>' : '<p class="nota-grigia">Non vi ha ancora detto niente di voi.</p>';
    if (tutto && altre.length) {
      var ordinate = [];
      altre.forEach(function (x) {
        if (ordinate.indexOf(x) >= 0) return;
        ordinate.push(x);
        altre.forEach(function (y) { if (y !== x && y.alternativa === x.id && ordinate.indexOf(y) < 0) ordinate.push(y); });
      });
      html += '<p class="nota-grigia">Ancora da sentire (lo spoiler «Tutto» le mostra prima del loro momento):</p>' +
        '<ul class="reazioni-scheda reazioni-da-sentire">' + ordinate.map(function (x, i) {
          var coppia = x.alternativa && i > 0 && ordinate[i - 1].id === x.alternativa;
          return '<li class="nota-grigia">' + esc(x.riassunto || temaDi(x.argomento)) +
            (coppia ? ' <span>(in alternativa alla voce sopra: ne sentirete una sola)</span>' : '') + '</li>';
        }).join('') + '</ul>';
    }
    var mostrate = tutto ? dette.concat(altre) : dette;
    var sempre = mostrate.filter(function (x) { return x.sempre; });
    var karma = mostrate.filter(function (x) { return !x.sempre && x.tipo === 'karma'; });
    var una = mostrate.filter(function (x) { return !x.sempre && x.tipo !== 'karma'; });
    var quelle = sempre.map(function (x) { return 'quella ' + x.argomento; }).join(' e '), frasi = [];
    if (una.length) frasi.push('ve lo dice una volta sola' + (sempre.length ? ', tranne ' + quelle + ', che vi ripete a ogni visita' : ''));
    else if (sempre.length) frasi.push(karma.length ? quelle + ' ve la ripete a ogni visita' : 've lo ripete a ogni visita');
    if (karma.length) {
      frasi.push('il richiamo per il karma basso' + (frasi.length ? ', invece,' : '') + ' ve lo rifà se ci riparlate col karma risalito' +
        (tutto && karma[0].si_rispegne ? ' (a ' + karma[0].si_rispegne + ' o più)' : '') + ' e poi il karma ricade');
    }
    return html + '<p class="nota-grigia">Ciò che il mondo dice di voi e delle vostre imprese: ' + frasi[0] + '.' +
      (frasi[1] ? ' ' + maiuscola(frasi[1]) + '.' : '') + '</p>';
  }
  function soloLettere(s) { return U6.normalizza(s).replace(/[^a-z0-9]+/g, ''); }
  function senzaAccenti(s) { return String(s || '').normalize('NFD').replace(/[̀-ͯ]/g, ''); }
  function appuntiDi(v) {
    var chiave = soloLettere(v.nome), cerca = v.id >= 2 && v.id <= 187 && !SOLO_TAG[v.id];
    var re = cerca ? new RegExp('(^|[^A-Za-z0-9])' + senzaAccenti(v.nome).replace(/[.*+?^${}()|[\]\\]/g, '\\$&') + '(?![A-Za-z0-9])') : null;
    return appunti.filter(function (a) {
      if ((a.tag || []).some(function (t) { return soloLettere(t) === chiave; })) return true;
      return re ? re.test(senzaAccenti((a.titolo || '') + '\n' + (a.testo || ''))) : false;
    });
  }
  function testoAppunti(v) {
    var lista = appuntiDi(v);
    if (!lista.length) {
      return '<p class="nota-grigia">Nessuna pagina del Quaderno ne parla: un tag col suo nome ne collega una.</p>';
    }
    return '<ul class="appunti-scheda">' + lista.slice(0, 20).map(function (a) {
      return '<li><a href="quaderno.php#appunto=' + (+a.id || 0) + '">' + esc(a.titolo || 'Senza titolo') + '</a>' +
        ((a.tag || []).length ? ' ' + a.tag.map(function (t) { return '<span class="tag-in-linea">#' + esc(t) + '</span>'; }).join(' ') : '') + '</li>';
    }).join('') + '</ul>' + (lista.length > 20 ? '<p class="nota-grigia">' + (lista.length - 20 === 1 ? 'E un\'altra.' : 'E altre ' + (lista.length - 20) + '.') + '</p>' : '');
  }
  // le schermate dove probabilmente c'e': era nella compagnia, o stava (secondo l'agenda) nella finestra del gioco
  function schermateDi(v) {
    var lista = stato && Array.isArray(stato.schermate) ? stato.schermate : [];
    return lista.filter(function (s) {
      if ((s.compagnia || []).indexOf(v.id) >= 0) return true;
      var q = momentoDi({ data: s.gioco, ora: s.gioco }), p = q.ora === null || typeof s.x !== 'number' ? null : posizione(v.id, q);
      return p && p.z === s.z && Math.abs(p.x - s.x) <= RAGGIO_VISTA && Math.abs(p.y - s.y) <= RAGGIO_VISTA;
    });
  }
  function testoSchermate(v) {
    var lista = schermateDi(v);
    if (!lista.length) return '<p class="nota-grigia">Nessuna schermata dove, secondo la sua agenda, stava davanti all\'Avatar.</p>';
    return '<ul class="schermate-scheda">' + lista.slice(0, SCHERMATE_MAX).map(function (s) {
      var quando = s.gioco ? U6.dataGioco(String(s.gioco).split(' ')[0], String(s.gioco).split(' ')[1]) : U6.dataReale(s.reale);
      var id = +s.id || 0;
      return '<li><a href="archivio.php#schermata=' + id + '"><img src="api.php?azione=immagine&amp;id=' + id + '&amp;tipo=miniatura" alt="Schermata del ' +
        esc(quando) + '" loading="lazy"><span>' + esc(quando) + '</span></a></li>';
    }).join('') + '</ul><p class="nota-grigia">Dove stava secondo la sua agenda a quell\'ora, o nella compagnia: una stima.</p>';
  }
  // lo stato di un ritratto personale nel gioco (inc/api_ritratti.php)
  var STATI_RITRATTO = {
    applicato: 'è nel gioco', in_attesa: 'entra nel gioco al prossimo avvio', rifiutato: 'il gioco l\'ha rifiutato',
    da_togliere: 'spento: esce dal gioco al prossimo avvio', spento: 'spento'
  };
  // il ritratto personale: caricarne uno (il dialogo di assets/ritratti.js), e di quello che c'e' lo stato, la levetta
  // per spegnerlo (si torna all'originale con un clic) e l'eliminazione, che chiede conferma
  function testoRitratto(v) {
    var chiave = chiaveRitratto(v);
    if (!chiave || !conRitratti()) return '';
    var r = personali[chiave];
    var html = '<div class="ritratto-personale">';
    if (r) {
      html += '<p class="stato-ritratto">' + (r.url ? '<img class="ritratto-piccolo" src="' + esc(r.url) + '" width="56" height="64" alt="Il ritratto personale">' : '') +
        '<span>Ritratto personale: ' + esc(STATI_RITRATTO[r.stato] || (r.attivo ? 'acceso' : 'spento')) +
        (r.motivo ? ' (' + esc(r.motivo) + ')' : '') + '.</span></p>' +
        '<p class="pulsanti"><button type="button" data-ritratto="' + esc(chiave) + '">Cambialo…</button>' +
        (typeof U6.Ritratti.attiva === 'function' ? '<button type="button" data-attiva="' + esc(chiave) + '" data-valore="' + (r.attivo ? '0' : '1') + '">' +
          (r.attivo ? 'Torna all\'originale' : 'Riaccendilo') + '</button>' : '') +
        (typeof U6.Ritratti.elimina === 'function' ? '<button type="button" class="pericolo" data-elimina="' + esc(chiave) + '">Elimina</button>' : '') +
        '</p>';
    } else {
      html += '<p class="pulsanti"><button type="button" data-ritratto="' + esc(chiave) + '">Ritratto personale…</button></p>';
    }
    return html + '<p class="nota-grigia esito-ritratto" role="status"></p></div>';
  }
  function scheda(v) {
    var noto = conosciuto(v.id);
    var testa = '<div class="scheda-testa">' + vista(v, true, noto) + '<div class="scheda-testo">' +
      '<h2 id="scheda-nome">' + esc(v.nome) + '</h2>' +
      '<p class="luogo-scheda">' + esc([luogoDi(v), v.compagno ? 'può unirsi alla compagnia' : '', noto ? '' : 'non ancora incontrato']
        .filter(Boolean).join(' · ')) + '</p>' +
      (v.aspetto ? '<p class="guarda">Vedete ' + esc(v.aspetto.replace(/\.?$/, '.')) + '</p>' : '') +
      (v.lavoro ? '<blockquote class="presentazione">' + esc(v.lavoro) + '</blockquote>' : '') + testoRitratto(v) +
      (membroDi(v.id) && U6.Compagno ? '<p class="pulsanti pulsanti-compagno"><button type="button" data-compagno="' + v.id +
        '" aria-haspopup="dialog">Scheda della compagnia</button></p>' : '') + '</div></div>';
    if (v.id === 1) {
      return testa + (membroDi(1) && U6.Compagno ? '<p class="pulsanti pulsanti-compagno"><button type="button" data-compagno="1"' +
        ' aria-haspopup="dialog">Scheda della compagnia</button></p>' : '') +
        sezione('Il ritratto', '<p>' + (stato && stato.avatar && typeof stato.avatar.ritratto === 'number' ?
        'Il ritratto che avete scelto alla creazione dell\'Avatar, il ' + (stato.avatar.ritratto + 1) + 'º dei dodici.' :
        'Il ritratto dell\'Avatar arriva col primo stato della partita.') + '</p>');
    }
    var bottega = testoBottega(v);
    return testa +
      sezione('Dove e quando', testoAgenda(v)) +
      (bottega ? sezione('Bottega', bottega, 'sezione-bottega') : '') +
      sezione('Il primo incontro', testoIncontro(v)) +
      sezione('Missioni', testoMissioni(v)) +
      sezione('Che cosa sapete di ' + v.nome, testoSapere(v)) +
      (testoReazioni(v) ? sezione('Vi ha parlato di…', testoReazioni(v)) : '') +
      sezione('Conversazioni', testoConversazioni(v)) +
      sezione('Appunti', testoAppunti(v)) +
      (conArchivio && stato && Array.isArray(stato.schermate) ? sezione('Schermate', testoSchermate(v)) : '');
  }
  function voceDi(id) {
    if (id === 1) return { id: 1, nome: stato && stato.avatar && stato.avatar.nome ? stato.avatar.nome : 'Avatar', ritratto: false, sprite: 1785, bit: [] };
    return perId[id] || null;
  }
  function apriScheda(id, da) {
    var v = voceDi(id);
    if (!v || (!conosciuto(id) && livelloSpoiler() < 2)) return false;
    aperta = id;
    apertoDa = da || null;
    el('scheda-corpo').innerHTML = scheda(v);
    if (id !== 1) riempiConversazioni(v);
    var d = el('scheda');
    if (!d.open) d.showModal();
    // dall'inizio, col fuoco sul nome (il lettore di schermo lo legge, e Tab va ai comandi della scheda)
    d.querySelector('form').scrollTop = 0;
    var h = el('scheda-nome');
    if (h) { h.setAttribute('tabindex', '-1'); h.focus(); }
    try { history.replaceState(history.state, '', '#png=' + id); } catch (e) { /* niente */ }
    return true;
  }
  // la scheda aperta ridisegnata (dati nuovi, spoiler, un ritratto cambiato): restano il punto in cui si legge e il
  // fuoco sul pulsante del ritratto che l'aveva. I pulsanti in attesa della risposta non si disabilitano (il browser
  // toglierebbe loro il fuoco, che cadrebbe sul body dietro il dialogo): aria-disabled; e se il fuoco e' caduto
  // comunque, vale il pulsante premuto per ultimo (ritrattoPremuto)
  function ridisegnaScheda() {
    if (aperta === null || !el('scheda').open) return;
    var v = voceDi(aperta);
    if (!v || (!conosciuto(aperta) && livelloSpoiler() < 2)) { el('scheda').close(); return; }
    var corpo = el('scheda-corpo'), form = el('scheda').querySelector('form'), su = form.scrollTop;
    var att = document.activeElement, sel = null;
    if (att && corpo.contains(att) && att.dataset) {
      ['ritratto', 'attiva', 'elimina'].forEach(function (k) { if (att.dataset[k]) sel = 'button[data-' + k + ']'; });
    } else if (ritrattoPremuto && (!att || att === document.body)) {
      sel = 'button[data-' + ritrattoPremuto + ']';
    }
    ritrattoPremuto = null;
    var campo = corpo.querySelector('.campo-cerca-conv'), nelCampo = campo && document.activeElement === campo;
    corpo.innerHTML = scheda(v);
    if (aperta !== 1) riempiConversazioni(v, false);
    form.scrollTop = su;
    if (nelCampo && corpo.querySelector('.campo-cerca-conv')) corpo.querySelector('.campo-cerca-conv').focus();
    var b = sel ? corpo.querySelector(sel) || corpo.querySelector('.ritratto-personale button') : null;
    if (b) b.focus();
  }

  // --- le conversazioni (F5.6B, proposta 21) ------------------------------------------------------------------------
  var IN_ATTESA = '<p class="caricamento" role="status"><span class="ankh-gira" aria-hidden="true"></span> Un momento…</p>';
  function partitaConv() { return stato && stato.partita ? stato.partita : null; }
  function parametri(extra) {
    var p = {}, n = partitaConv();
    if (n) p.partita = n;
    Object.keys(extra || {}).forEach(function (k) { if (extra[k] !== '' && extra[k] !== null && extra[k] !== undefined) p[k] = extra[k]; });
    return p;
  }
  function soloGiorno(iso) { return U6.dataReale(iso).split(',')[0]; }
  // la data di gioco di una conversazione ('M-GG-AAAA HH:MM'), a parole
  function quandoGioco(g) {
    var p = String(g || '').split(' ');
    return g ? U6.dataGioco(p[0], p[1]) : '';
  }
  // un testo con alcune parole evidenziate (<mark>): si lavora sul testo in chiaro e si fa l'escape pezzo per pezzo.
  // segni: [{parola, classe, titolo, intera}] (le parole chiave della riga e, con la ricerca, le parole cercate); il
  // confronto non guarda maiuscole e accenti, e una parola chiave (intera) vale solo come parola a se'
  function evidenzia(testo, segni) {
    // il testo piano carattere per carattere, perche' le posizioni restino quelle del testo in chiaro
    var t = String(testo || ''), tratti = [], ultimi = [], piano = '', i, ch, n;
    for (i = 0; i < t.length; i++) {
      ch = t.charAt(i);
      n = U6.normalizza(ch);
      piano += n.length === 1 ? n : ch.toLowerCase().length === 1 ? ch.toLowerCase() : '\u0000';
    }
    segni.forEach(function (s) {
      var q = U6.normalizza(s.parola);
      if (!q) return;
      var da = 0;
      while ((i = piano.indexOf(q, da)) >= 0) {
        var prima = i > 0 ? piano.charAt(i - 1) : '', dopo = piano.charAt(i + q.length);
        var intera = !/[a-z0-9]/.test(prima) && !/[a-z0-9]/.test(dopo);
        if (!s.intera || intera) tratti.push({ da: i, a: i + q.length, s: s });
        da = i + q.length;
      }
    });
    // i tratti in ordine, senza sovrapposizioni (vince il primo, poi il piu' lungo); due segni sullo stesso tratto (una
    // parola chiave che e' anche cercata) si sommano
    tratti.sort(function (a, b) { return a.da - b.da || (b.a - b.da) - (a.a - a.da); });
    var html = '', pos = 0, ultimo = null;
    tratti.forEach(function (x) {
      if (ultimo && x.da === ultimo.da && x.a === ultimo.a) {
        ultimo.classi.push(x.s.classe);
        if (!ultimo.titolo) ultimo.titolo = x.s.titolo;
        return;
      }
      if (x.da < pos) return;
      ultimo = { da: x.da, a: x.a, classi: [x.s.classe], titolo: x.s.titolo, prima: t.slice(pos, x.da) };
      ultimi.push(ultimo);
      pos = x.a;
    });
    ultimi.forEach(function (u) {
      html += esc(u.prima) + '<mark class="' + u.classi.join(' ') + '"' + (u.titolo ? ' title="' + esc(u.titolo) + '"' : '') + '>' +
        esc(t.slice(u.da, u.a)) + '</mark>';
    });
    return html + esc(t.slice(pos));
  }
  // le parole di un PNG nella partita (azione parole con npc), chieste una volta per PNG e per partita
  var paroleDi = {};
  function parolePng(npc) {
    var k = partitaConv() + ':' + npc;
    if (!paroleDi[k]) {
      paroleDi[k] = U6.api('parole', null, parametri({ npc: npc })).then(function (r) { return r && !r.errore ? r : null; },
        function () { delete paroleDi[k]; return null; });
    }
    return paroleDi[k];
  }
  // le parole viste e mai chieste a quel PNG, gia' arrivate, per segnarle nel testo: nome piano -> true
  var paroleLette = {};
  function maiChieste(npc) {
    var d = paroleLette[partitaConv() + ':' + npc], r = {};
    (d && d.mai_chieste || []).forEach(function (p) { r[U6.normalizza(p.parola)] = true; });
    return r;
  }
  // il testo di una conversazione: le righe del PNG, dell'Avatar (la parola chiesta) e del narratore; le parole chiave
  // evidenziate come nel gioco, quelle mai chieste a quel PNG con un segno in piu'
  function trascrizione(c, q) {
    var mc = maiChieste(c.npc), cercate = String(q || '').trim().split(/\s+/).filter(Boolean);
    var righe = (c.righe || []).map(function (r) {
      var segni = (r.evidenziate || []).map(function (p) {
        var m = mc[U6.normalizza(p)];
        return { parola: p, intera: true, classe: 'parola-evidenziata' + (m ? ' mai-chiesta' : ''),
          titolo: m ? 'parola chiave che non avete mai chiesto' : 'parola chiave' };
      }).concat(cercate.map(function (p) { return { parola: p, intera: false, classe: 'cercata', titolo: '' }; }));
      if (r.chi === 'avatar') {
        // cio' che si e' scritto: una domanda (parola), un si' o un no, un numero; Invio da solo e' «(Invio)»; una domanda
        // a cui ha risposto il jolly del copione («Non posso aiutarvi») e' «a vuoto» (TELEMETRIA.md §8.2)
        var detto = r.parola || r.testo;
        return '<li class="riga-conv riga-avatar"><span class="chi-conv">Voi:</span> ' +
          (detto ? evidenzia(detto, segni) : '<span class="spento">(Invio)</span>') +
          (r.risposta === 0 && detto ? ' <span class="spento" title="Non è una sua parola chiave: ha risposto a vuoto">(a vuoto)</span>' : '') + '</li>';
      }
      return '<li class="riga-conv riga-' + (r.chi === 'png' ? 'png' : 'narratore') + '">' + evidenzia(r.testo, segni) + '</li>';
    }).join('');
    var nonChieste = c.evidenziate_non_chieste || [];
    return '<ol class="trascrizione">' + (righe || '<li class="vuoto">Nessuna riga.</li>') + '</ol>' +
      (nonChieste.length ? '<p class="nota-grigia parole-lasciate">Parole chiave lasciate in sospeso in questa conversazione: ' +
        nonChieste.map(function (p) { return '<span class="tag-in-linea">' + esc(p) + '</span>'; }).join(', ') + '.</p>' : '');
  }
  // una voce dell'elenco: il riassunto (quando, con chi, dove, quante domande) che apre il testo; conChi: il nome del
  // PNG (nella vista della partita, non nella sua scheda)
  function voceConv(c, conChi, q, aperta) {
    var dove = c.luogo ? (c.luogo === 'Castello di Lord British' ? 'al ' + c.luogo : 'a ' + c.luogo) : '';
    var quando = quandoGioco(c.gioco_inizio) || U6.dataReale(c.reale_inizio);
    var testa = '<span class="quando-conv">' + esc(quando) + '</span>' + (conChi ? ' · <strong class="con-chi">' + esc(c.nome) + '</strong>' : '') +
      (dove ? ' · ' + esc(dove) : '') + ' · ' + plurale(c.domande || 0, 'domanda', 'domande') +
      (c.abbandonata ? ' <span class="bollo" title="Un caricamento ha riportato il gioco a prima di questa conversazione">ramo lasciato</span>' : '') +
      (c.interrotta ? ' <span class="bollo" title="Il gioco si è chiuso, o si è caricato un salvataggio, a metà conversazione">interrotta</span>' : '') +
      (c.troncata ? ' <span class="bollo" title="Più lunga di quanto il registro del motore tiene: il testo è tagliato">tagliata</span>' : '') +
      '<span class="reale-conv">' + esc(U6.dataReale(c.reale_inizio)) + '</span>';
    var trovate = (c.trovate || []).map(function (r) {
      var cercate = String(q || '').trim().split(/\s+/).filter(Boolean).map(function (p) { return { parola: p, classe: 'cercata' }; });
      return '<li class="riga-conv riga-' + (r.chi === 'avatar' ? 'avatar' : r.chi === 'png' ? 'png' : 'narratore') + '">' +
        (r.chi === 'avatar' ? '<span class="chi-conv">Voi:</span> ' : '') + evidenzia(r.testo, cercate) + '</li>';
    }).join('');
    var t = testi[c.id] && paroleLette[partitaConv() + ':' + c.npc] !== undefined ? testi[c.id] : null;
    return '<li class="voce-conv"><details data-conv="' + c.id + '" data-npc="' + c.npc + '"' + (aperta ? ' open' : '') + '><summary>' + testa + '</summary>' +
      '<div class="testo-conv">' + (t ? trascrizione(t, q) : IN_ATTESA) + '</div></details>' +
      (trovate ? '<ol class="trovate-conv" aria-label="Righe che contengono le parole cercate">' + trovate + '</ol>' : '') + '</li>';
  }
  // apre il testo di una conversazione (alla prima apertura lo chiede ad api.php)
  function caricaTesto(d, q) {
    var id = +d.dataset.conv, box = d.querySelector('.testo-conv'), npc = +d.dataset.npc;
    var k = partitaConv() + ':' + npc;
    if (testi[id] && paroleLette[k] !== undefined) { box.innerHTML = trascrizione(testi[id], q); return; }
    Promise.all([testi[id] ? testi[id] : U6.api('conversazione', null, { id: id }).then(function (r) {
      if (!r || !r.conversazione) throw new Error(r && r.errore || 'risposta non valida');
      return (testi[id] = r.conversazione);
    }), parolePng(npc)]).then(function (r) {
      paroleLette[k] = r[1];
      if (d.isConnected) box.innerHTML = trascrizione(r[0], q);
    }).catch(function (e) {
      if (d.isConnected) box.innerHTML = '<p class="vuoto">Il testo non si legge adesso (' + esc(e.message) + '): riprovate fra poco.</p>';
    });
  }
  // niente da mostrare: il registro non c'e' ancora, o non ha conversazioni (della partita, o con chi: il nome)
  function senzaRegistro(r, chi) {
    return '<p class="in-arrivo-personaggi"><span class="bollo">motore</span><span>' + (!r || r.tabella === false ?
      'Il registro delle conversazioni non c\'è ancora in questa cronaca: lo scrive ScummVM a ogni dialogo chiuso, e il diario ' +
      'lo raccoglie.' : chi ? 'Nessuna conversazione con ' + esc(chi) + ' nel registro di questa partita.' :
      'Nessuna conversazione nel registro di questa partita.') + '</span></p>';
  }

  // il riquadro «Conversazioni» nella scheda di un personaggio: si riempie dopo, con due richieste
  function testoConversazioni(v) {
    return '<div class="conversazioni-png" data-npc="' + v.id + '">' +
      (convScheda && convScheda.npc === v.id && convScheda.html ? convScheda.html : IN_ATTESA) + '</div>';
  }
  function htmlConvScheda(v) {
    var c = convScheda, l = c.lista, p = c.parole, r = riepilogo && riepilogo[v.id];
    if (!l || l.tabella === false || (!r && !l.totale && !c.q)) return senzaRegistro(l, v.nome);
    var html = '';
    if (r) {
      html += '<p class="riassunto-conv">' + plurale(r.conversazioni, 'conversazione', 'conversazioni') + ', ' +
        plurale(r.domande, 'domanda', 'domande') + (r.prima ? '; la prima il ' + esc(soloGiorno(r.prima)) +
        (r.ultima && soloGiorno(r.ultima) !== soloGiorno(r.prima) ? ', l\'ultima il ' + esc(soloGiorno(r.ultima)) : '') : '') + '.</p>';
    }
    if (p && p.tabella !== false) {
      var chieste = p.chieste || [], mc = p.mai_chieste || [];
      // due righe nei font del gioco, ognuna un blocco suo: l'etichetta (Narrativa) e accanto le parole (Pergamena) in un
      // elenco a capo da se', cosi' ogni parola e ogni sigillo partono da un pixel intero (COMPONENTI.md, regola 2)
      html += '<div class="parole-png"><div class="riga-parole"><span class="etichetta-parole" id="etichetta-chieste-' + v.id + '">Parole chieste</span>' +
        (chieste.length ? '<ul class="elenco-parole chieste" aria-labelledby="etichetta-chieste-' + v.id + '">' + chieste.map(function (x) {
          return '<li class="parola-chiesta">' + esc(x.parola) + '</li>';
        }).join('') + '</ul>' : '<span class="nessuna-parola spento">nessuna</span>') + '</div>' +
        '<div class="riga-parole riga-mai"><span class="etichetta-parole" id="etichetta-mai-' + v.id + '">Mai chieste</span>' + (mc.length ?
          '<ul class="elenco-parole parole-mai" aria-labelledby="etichetta-mai-' + v.id + '">' + mc.map(function (x) {
            return '<li><button type="button" class="tag" data-parola="' + esc(x.parola) + '" title="Cerca dove ve l\'ha detta">' + esc(x.parola) + '</button></li>';
          }).join('') + '</ul>' : '<span class="nessuna-parola spento">nessuna: avete chiesto tutto ciò che avete letto evidenziato</span>') + '</div>' +
        '<p class="nota-grigia">«Mai chieste»: le parole chiave che avete letto evidenziate nelle sue risposte e non gli avete mai chiesto.' +
        (mc.length ? ' Un clic cerca dove le ha dette.' : '') + '</p></div>';
    }
    html += '<label class="cerca-conv"><span class="nascosto">Cerca nelle conversazioni con ' + esc(v.nome) + '</span><input type="search"' +
      ' class="campo-cerca-conv" value="' + esc(c.q) + '" placeholder="Cerca in ciò che vi siete detti…" autocomplete="off" spellcheck="false"></label>';
    var voci = l.conversazioni || [];
    html += voci.length ? '<ol class="elenco-conv">' + voci.map(function (x) { return voceConv(x, false, c.q, c.aperte[x.id]); }).join('') + '</ol>' :
      '<p class="vuoto">' + (c.q ? 'Nessuna conversazione con queste parole.' : 'Nessuna conversazione.') + '</p>';
    if (l.totale > voci.length) {
      html += '<p class="nota-grigia">Le ' + voci.length + ' più recenti di ' + l.totale + '. ' +
        '<button type="button" class="come-link" data-tutte-conv="' + v.id + '">Tutte, nella vista Conversazioni</button></p>';
    } else if (voci.length) {
      html += '<p><button type="button" class="come-link" data-tutte-conv="' + v.id + '">Nella vista Conversazioni</button></p>';
    }
    return html;
  }
  function riempiConversazioni(v, forza) {
    var box = el('scheda-corpo').querySelector('.conversazioni-png[data-npc="' + v.id + '"]');
    if (!box) return;
    if (!convScheda || convScheda.npc !== v.id || convScheda.partita !== partitaConv()) {
      convScheda = { npc: v.id, partita: partitaConv(), q: '', lista: null, parole: null, aperte: {}, html: null };
      forza = true;
    }
    if (!forza && convScheda.html) return;
    var c = convScheda, q = c.q;
    if (forza) delete paroleDi[partitaConv() + ':' + v.id];
    Promise.all([U6.api('conversazioni', null, parametri({ npc: v.id, q: q })), parolePng(v.id)])
      .then(function (r) {
        if (convScheda !== c || c.q !== q) return;
        if (!r[0] || r[0].errore) throw new Error(r[0] && r[0].errore || 'risposta non valida');
        c.lista = r[0];
        c.parole = r[1];
        paroleLette[partitaConv() + ':' + v.id] = r[1];
        disegnaConvScheda(v);
      }).catch(function (e) {
        if (convScheda !== c) return;
        var b = el('scheda-corpo').querySelector('.conversazioni-png[data-npc="' + v.id + '"]');
        if (b) b.innerHTML = '<p class="vuoto">Le conversazioni non si leggono adesso (' + esc(e.message) + '): riprovate fra poco.</p>';
      });
  }
  // ridisegna il riquadro tenendo il fuoco nel campo di ricerca (e il cursore dov'era)
  function disegnaConvScheda(v) {
    var box = el('scheda-corpo').querySelector('.conversazioni-png[data-npc="' + v.id + '"]');
    if (!box) return;
    var campo = box.querySelector('.campo-cerca-conv'), fuoco = campo && document.activeElement === campo;
    var cursore = fuoco ? campo.selectionStart : null;
    convScheda.html = htmlConvScheda(v);
    box.innerHTML = convScheda.html;
    box.querySelectorAll('details[open][data-conv]').forEach(function (d) { caricaTesto(d, convScheda.q); });
    if (fuoco) {
      var c = box.querySelector('.campo-cerca-conv');
      if (c) { c.focus(); try { c.setSelectionRange(cursore, cursore); } catch (e) { /* niente */ } }
    }
  }
  var attesaCerca = 0;
  el('scheda').addEventListener('input', function (e) {
    var c = e.target.closest('.campo-cerca-conv'), v = aperta === null ? null : voceDi(aperta);
    if (!c || !v || !convScheda) return;
    clearTimeout(attesaCerca);
    attesaCerca = setTimeout(function () {
      convScheda.q = c.value.trim();
      convScheda.html = null;
      riempiConversazioni(v);
    }, 300);
  });
  el('scheda').addEventListener('toggle', function (e) {
    var d = e.target;
    if (!d.matches || !d.matches('details[data-conv]') || !convScheda) return;
    if (d.open) { convScheda.aperte[d.dataset.conv] = true; caricaTesto(d, convScheda.q); } else delete convScheda.aperte[d.dataset.conv];
  }, true);
  el('scheda').addEventListener('click', function (e) {
    var b = e.target.closest('button[data-parola], button[data-tutte-conv], button[data-compagno]');
    var v = aperta === null ? null : voceDi(aperta);
    if (!b || !v) return;
    if (b.dataset.parola) {
      var c = el('scheda-corpo').querySelector('.campo-cerca-conv');
      convScheda.q = b.dataset.parola;
      convScheda.html = null;
      if (c) { c.value = b.dataset.parola; c.focus(); }
      riempiConversazioni(v);
    } else if (b.dataset.tutteConv) {
      var npc = b.dataset.tutteConv;
      el('scheda').close();
      mostraVista('conversazioni', { npc: npc, q: '' }, true);
      el('cerca-conv').focus();
    } else if (b.dataset.compagno) {
      apriCompagno(+b.dataset.compagno, b);
    }
  });

  // --- la vista «Conversazioni» della partita --------------------------------------------------------------------------
  function mostraVista(quale, filtri, scorri) {
    reg.attiva = quale === 'conversazioni' ? 'conversazioni' : 'album';
    statoScelte('scelta-vista', 'vista', reg.attiva);
    el('vista-album').hidden = reg.attiva !== 'album';
    el('vista-conversazioni').hidden = reg.attiva !== 'conversazioni';
    if (reg.attiva === 'conversazioni') {
      if (filtri) {
        if (filtri.npc !== undefined) reg.npc = String(filtri.npc);
        if (filtri.q !== undefined) reg.q = filtri.q;
        el('cerca-conv').value = reg.q;
      }
      scriviPngConv();
      caricaVista(true);
      if (scorri) el('scelta-vista').scrollIntoView({ block: 'start' });
    }
    try {
      history.replaceState(history.state, '', reg.attiva === 'conversazioni' ? '#conversazioni' : location.pathname + location.search);
    } catch (e) { /* niente */ }
  }
  function scriviPngConv() {
    var s = el('png-conv'), lista = riepilogo ? Object.keys(riepilogo).map(function (k) { return riepilogo[k]; }) : [];
    lista.sort(function (a, b) { return a.nome.localeCompare(b.nome, 'it') || a.npc - b.npc; });
    if (reg.npc && !lista.some(function (x) { return String(x.npc) === reg.npc; })) {
      var v = perId[+reg.npc];
      lista.push({ npc: +reg.npc, nome: v ? v.nome : 'personaggio n. ' + reg.npc, conversazioni: 0 });
    }
    s.innerHTML = '<option value="">tutti</option>' + lista.map(function (x) {
      return '<option value="' + x.npc + '"' + (String(x.npc) === reg.npc ? ' selected' : '') + '>' + esc(x.nome) +
        ' (' + (x.conversazioni || 0) + ')</option>';
    }).join('');
  }
  var caricamentoVista = 0;
  function caricaVista(daCapo) {
    var mio = ++caricamentoVista;
    if (daCapo) { reg.pagina = 1; reg.voci = []; }
    el('stato-conv').textContent = 'Un momento…';
    el('elenco-conv').setAttribute('aria-busy', 'true');
    U6.api('conversazioni', null, parametri({ npc: reg.npc, q: reg.q, pagina: reg.pagina })).then(function (r) {
      if (mio !== caricamentoVista) return;
      if (!r || r.errore || !Array.isArray(r.conversazioni)) throw new Error(r && r.errore || 'risposta non valida');
      leggiRiepilogo(r.per_png);
      reg.voci = reg.voci.concat(r.conversazioni);
      reg.totale = r.totale;
      reg.caricata = r;
      disegnaVista();
    }).catch(function (e) {
      if (mio !== caricamentoVista) return;
      el('stato-conv').textContent = 'Le conversazioni non si leggono adesso (' + e.message + '): riprovate fra poco.';
      el('elenco-conv').setAttribute('aria-busy', 'false');
    });
  }
  function disegnaVista() {
    var r = reg.caricata, voci = reg.voci, n = reg.npc ? perId[+reg.npc] : null;
    var chi = reg.npc ? (riepilogo && riepilogo[reg.npc] ? riepilogo[reg.npc].nome : n ? n.nome : 'lui') : '';
    if (!r || r.tabella === false || (!reg.q && !reg.npc && !r.totale)) {
      el('stato-conv').textContent = '';
      el('elenco-conv').innerHTML = '<li>' + senzaRegistro(r) + '</li>';
    } else {
      el('stato-conv').textContent = (r.totale ? plurale(r.totale, 'conversazione', 'conversazioni') : 'Nessuna conversazione') +
        (reg.npc ? ' con ' + chi : '') + (reg.q ? ' con «' + reg.q + '»' : '') + (voci.length < r.totale ? ': le prime ' + voci.length + '.' : '.');
      el('elenco-conv').innerHTML = voci.map(function (c) { return voceConv(c, !reg.npc, reg.q, reg.aperte[c.id]); }).join('');
      el('elenco-conv').querySelectorAll('details[open][data-conv]').forEach(function (d) { caricaTesto(d, reg.q); });
    }
    el('elenco-conv').setAttribute('aria-busy', 'false');
    el('altre-conv').hidden = !r || voci.length >= r.totale;
  }
  collegaVista();
  function collegaVista() {
    el('scelta-vista').addEventListener('click', function (e) {
      var b = e.target.closest('button[data-vista]');
      if (b) mostraVista(b.dataset.vista);
    });
    var attesa = 0;
    el('cerca-conv').addEventListener('input', function () {
      clearTimeout(attesa);
      var c = this;
      attesa = setTimeout(function () { reg.q = c.value.trim(); caricaVista(true); }, 300);
    });
    el('png-conv').addEventListener('change', function () { reg.npc = this.value; caricaVista(true); });
    el('altre-conv').addEventListener('click', function () { reg.pagina++; caricaVista(false); });
    el('elenco-conv').addEventListener('toggle', function (e) {
      var d = e.target;
      if (!d.matches || !d.matches('details[data-conv]')) return;
      if (d.open) { reg.aperte[d.dataset.conv] = true; caricaTesto(d, reg.q); } else delete reg.aperte[d.dataset.conv];
    }, true);
  }
  function leggiRiepilogo(per) {
    if (!Array.isArray(per)) return;
    riepilogo = {};
    per.forEach(function (x) { if (x && typeof x.npc === 'number') riepilogo[x.npc] = x; });
  }
  // il riepilogo per l'album (chi ha parole mai chieste) e per la scelta del PNG nella vista: con la partita
  function caricaRiepiloghi() {
    return Promise.all([U6.api('conversazioni', null, parametri({})).catch(function () { return null; }),
      U6.api('parole', null, parametri({})).catch(function () { return null; })]).then(function (r) {
      var prima = riepilogo ? Object.keys(riepilogo).join(',') : '';
      if (r[0] && Array.isArray(r[0].per_png)) leggiRiepilogo(r[0].per_png); else riepilogo = null;
      // chi ha una conversazione conta fra i conosciuti: se ne arriva uno nuovo, barre e album si rifanno
      if ((riepilogo ? Object.keys(riepilogo).join(',') : '') !== prima) { calcolaNoti(); disegnaBarre(); disegnaAlbum(); }
      mai = {};
      (r[1] && Array.isArray(r[1].per_png) ? r[1].per_png : []).forEach(function (x) { mai[x.npc] = x.mai_chieste; });
      el('riga-mai-chieste').hidden = !Object.keys(mai).some(function (k) { return mai[k] > 0; }) && !scelta.maiChieste;
      if (reg.attiva === 'conversazioni') scriviPngConv();
    });
  }

  // --- la compagnia di adesso (dallo stato dal vivo) e la sua scheda (U6.Compagno) --------------------------------------
  function membroDi(n) {
    return vivo && vivo.stato && Array.isArray(vivo.stato.compagnia) ? vivo.stato.compagnia.filter(function (c) { return c.n === n; })[0] : null;
  }
  function apriCompagno(n, da) {
    if (!U6.Compagno) return;
    U6.Compagno.apri(n, {
      vivo: vivo, da: da,
      // il ritratto personale, se la pagina mostra quelli
      ritratto: function (k, st) {
        if (scelta.ritratti !== 'personali') return null;
        var chiave = k === 1 ? (st && typeof st.ritratto === 'number' ? 'avatar-' + st.ritratto : null) :
          perId[k] && perId[k].ritratto_n ? 'png-' + tre(perId[k].ritratto_n) : null;
        return personale(chiave);
      },
      personaggio: function (k) { if (el('scheda').open) el('scheda').close(); apriScheda(k); },
      mappa: null
    });
  }
  function disegnaCompagnia() {
    var lista = U6.Compagno ? U6.Compagno.membri(vivo) : [], s = el('compagnia-adesso');
    s.hidden = !lista.length;
    if (!lista.length) return;
    var html = lista.map(function (m) {
      var v = perId[m.n], spr = v && v.sprite != null ? immagineSprite(v.sprite, false) : m.n === 1 ? immagineSprite(1785, false) : null;
      var veleno = (m.stati || []).indexOf('avvelenato') >= 0, critica = m.pf !== null && m.pf < 10;
      var detto = (m.nome || 'Avatar') + ', salute ' + (m.pf === null ? 'n.d.' : m.pf) + (m.pfmax !== null ? ' su ' + m.pfmax : '') +
        (veleno ? ', avvelenato' : '') + (critica ? ', in pericolo' : '') + ': la scheda della compagnia';
      return '<li><button type="button" class="membro-adesso" data-compagno="' + m.n + '"' +
        (veleno ? ' data-salute="veleno"' : critica ? ' data-salute="critica"' : '') + ' aria-haspopup="dialog" aria-label="' + esc(detto) + '">' +
        (spr ? '<img class="sprite-adesso" src="' + spr + '" width="16" height="16" alt="">' : '<span class="sprite-adesso"></span>') +
        '<span class="nome-adesso">' + esc(m.nome || 'Avatar') + '</span>' +
        '<span class="salute-adesso">' + (veleno ? 'V' : '') + (critica ? '!' : '') + ' ' + esc(m.pf === null ? 'n.d.' : String(m.pf)) + '</span></button></li>';
    }).join('');
    // la nota prima del confronto: il gioco si spegne (o si riaccende) senza che i membri cambino
    var nota = vivo.attivo ? 'Dal gioco acceso adesso.' :
      'L\'ultimo stato del gioco' + (vivo.eta != null ? ', di ' + (vivo.eta < 5400 ? plurale(Math.max(1, Math.round(vivo.eta / 60)), 'minuto', 'minuti') :
        plurale(Math.round(vivo.eta / 3600), 'ora', 'ore')) + ' fa' : '') + ': il gioco è spento.';
    if (el('nota-compagnia').textContent !== nota) el('nota-compagnia').textContent = nota;
    var ul = el('membri-adesso'), att = document.activeElement, k = att && ul.contains(att) ? att.dataset.compagno : null;
    if (ul.innerHTML === html) return;
    ul.innerHTML = html;
    if (k) { var b = ul.querySelector('[data-compagno="' + k + '"]'); if (b) b.focus(); }
  }
  el('membri-adesso').addEventListener('click', function (e) {
    var b = e.target.closest('[data-compagno]');
    if (b) apriCompagno(+b.dataset.compagno, b);
  });
  document.addEventListener('u6:vivo', function (e) {
    if (!e.detail || !e.detail.stato) return;
    vivo = e.detail;
    if (pronta) disegnaCompagnia();
  });

  // --- i comandi -------------------------------------------------------------------------------------------------------
  function statoScelte(id, attr, valore) {
    el(id).querySelectorAll('button').forEach(function (b) {
      var si = b.dataset[attr] === valore;
      b.classList.toggle('attivo', si);
      b.setAttribute('aria-pressed', String(si));
    });
  }
  function collegaScelte(id, attr, cambia) {
    el(id).addEventListener('click', function (e) {
      var b = e.target.closest('button');
      if (!b || !b.dataset[attr]) return;
      cambia(b.dataset[attr]);
      statoScelte(id, attr, b.dataset[attr]);
      disegnaAlbum();
    });
  }
  collegaScelte('scelta-ordine', 'ordine', function (v) { scelta.ordine = v; U6.scrivi('personaggi.ordine', v); });
  collegaScelte('scelta-mostra', 'mostra', function (v) { scelta.mostra = v; });
  collegaScelte('scelta-ritratti', 'ritratti', function (v) { scelta.ritratti = v; U6.scrivi('personaggi.ritratti', v); ridisegnaScheda(); });
  statoScelte('scelta-ordine', 'ordine', scelta.ordine);
  el('solo-compagni').addEventListener('change', function () { scelta.compagni = this.checked; disegnaAlbum(); });
  el('da-dirti').addEventListener('change', function () { scelta.daDirti = this.checked; disegnaAlbum(); });
  el('mai-chieste').addEventListener('change', function () { scelta.maiChieste = this.checked; disegnaAlbum(); });
  el('cerca-personaggio').addEventListener('input', function () { scelta.cerca = this.value; disegnaAlbum(); });
  el('album').addEventListener('click', function (e) {
    var b = e.target.closest('.figurina[data-id]');
    if (b) apriScheda(+b.dataset.id, b);
  });
  el('scheda').addEventListener('close', function () {
    aperta = null;
    try { history.replaceState(history.state, '', location.pathname + location.search); } catch (e) { /* niente */ }
    // il fuoco torna sulla figurina da cui si e' aperta (se c'e' ancora; l'album puo' essere stato ridisegnato)
    var b = apertoDa && document.contains(apertoDa) ? apertoDa : null;
    if (!b && apertoDa && apertoDa.dataset) b = el('album').querySelector('.figurina[data-id="' + apertoDa.dataset.id + '"]');
    if (b) b.focus();
  });
  // i pulsanti del ritratto personale; l'esito lo dice la riga sotto, il resto lo ridisegna l'evento 'u6:ritratto'
  function esitoRitratto(testo) {
    var r = el('scheda-corpo').querySelector('.esito-ritratto');
    if (r) r.textContent = testo;
  }
  // un pulsante in attesa della risposta: segnato (aria-disabled, che non toglie il fuoco) e sordo ai clic
  function inAttesa(b, si) {
    if (si) b.setAttribute('aria-disabled', 'true'); else b.removeAttribute('aria-disabled');
  }
  function azioneRitratto(b, promessa) {
    inAttesa(b, true);
    Promise.resolve(promessa).then(function (x) {
      if (x && x.errore) { inAttesa(b, false); esitoRitratto('Non riuscito: ' + x.errore + '.'); }
    }, function () { inAttesa(b, false); esitoRitratto('Non riuscito: il sito non risponde.'); });
  }
  el('scheda').addEventListener('click', function (e) {
    var b = e.target.closest('button[data-ritratto], button[data-attiva], button[data-elimina]');
    var v = aperta === null ? null : voceDi(aperta);
    if (!b || !v || !conRitratti() || b.getAttribute('aria-disabled') === 'true') return;
    if (b.dataset.ritratto) {
      var r = U6.Ritratti.apri(b.dataset.ritratto, v.nome, ritrattoOriginale(v));
      if (r && typeof r.catch === 'function') r.catch(function (err) { esitoRitratto('Il ritratto non si carica: ' + (err && err.message || err) + '.'); });
      return;
    }
    if (b.dataset.attiva) {
      ritrattoPremuto = 'attiva';
      azioneRitratto(b, U6.Ritratti.attiva(b.dataset.attiva, b.dataset.valore === '1'));
      return;
    }
    // eliminare non si disfa: il primo clic chiede conferma
    if (!b.dataset.conferma) {
      b.dataset.conferma = '1';
      b.textContent = 'Conferma: elimina';
      esitoRitratto('Il ritratto caricato si cancella dal sito; nel gioco torna l\'originale al prossimo avvio.');
      return;
    }
    ritrattoPremuto = 'elimina';
    azioneRitratto(b, U6.Ritratti.elimina(b.dataset.elimina));
  });
  function aggiornaPersonali() { return caricaPersonali().then(function () { disegnaAlbum(); ridisegnaScheda(); }); }
  // il dialogo dei ritratti (assets/ritratti.js) dice che un ritratto e' caricato, acceso, spento o eliminato
  document.addEventListener('u6:ritratto', aggiornaPersonali);
  el('partita').addEventListener('change', function () {
    partitaScelta = +this.value || null;
    caricaPartita();
  });
  document.addEventListener('u6:spoiler', function () {
    scriviSpoiler();
    if (pronta) disegnaBarre();
    disegnaAlbum();
    ridisegnaScheda();
  });
  // tornando sulla pagina, e ogni minuto a pagina visibile, di nuovo dalla cronaca: si gioca e si conosce gente
  document.addEventListener('visibilitychange', function () {
    if (document.visibilityState === 'visible' && pronta) caricaPartita(true);
  });
  setInterval(function () { if (!document.hidden && pronta) caricaPartita(true); }, 60000);
  window.addEventListener('hashchange', apriDaIndirizzo);
  function apriDaIndirizzo() {
    var m = /^#png=(\d{1,3})$/.exec(location.hash), c = /^#compagno=(\d{1,3})$/.exec(location.hash);
    if (m && pronta) apriScheda(+m[1]);
    if (c && pronta) apriCompagno(+c[1], null);
    if (location.hash === '#conversazioni' && pronta && reg.attiva !== 'conversazioni') mostraVista('conversazioni', null, true);
  }

  // --- caricamento -----------------------------------------------------------------------------------------------------
  function scriviPartite() {
    var partite = stato ? stato.partite || [] : [];
    var s = el('partita');
    el('scelta-partita').hidden = partite.length < 2;
    s.innerHTML = partite.map(function (p, i) {
      return '<option value="' + p.id + '"' + (+p.id === +stato.partita ? ' selected' : '') + '>' +
        // il numero distingue due partite dello stesso Avatar cominciate lo stesso giorno, come nel Diario e negli Annali
        esc((p.avatar || 'Avatar') + ' · ' + (i === 0 ? 'la più recente' : 'dal ' + U6.dataReale(p.inizio).split(',')[0]) +
          ' · n. ' + p.id) + '</option>';
    }).join('');
    var p = partite.filter(function (x) { return +x.id === +stato.partita; })[0];
    el('stato-album').textContent = !partite.length ? 'Il diario non ha ancora nessuna partita: si vedono Dupre, Shamino e Iolo, ' +
      'che viaggiano con voi dall\'inizio, e il resto come sagome.' :
      p ? 'La partita di ' + (p.avatar || 'Avatar') + ', ultimo segnale il ' + U6.dataReale(p.ultimo) + '.' : '';
  }
  function caricaPartita(silenziosa) {
    var mio = ++caricamento;
    var par = partitaScelta ? { partita: partitaScelta } : null;
    return Promise.all([
      U6.api('personaggi', null, par).then(function (r) {
        if (!r || !Array.isArray(r.partite)) throw new Error(r && r.errore || 'risposta non valida');
        // F6.2: le reazioni sentite della stessa partita (un'api.php di prima, o una cronaca illeggibile: valgono i flag)
        if (!r.partita) return [r, null];
        return U6.api('reazioni', null, { partita: r.partita }).then(function (x) { return [r, x && !x.errore ? x : null]; },
          function () { return [r, null]; });
      }),
      U6.api('appunti', null, { tipo: 'quaderno' }).then(function (r) { return r && Array.isArray(r.appunti) ? r.appunti : []; },
        function () { return []; })
    ]).then(function (r) {
      if (mio !== caricamento) return;
      // un aggiornamento che non porta niente di nuovo non ridisegna (il fuoco e le immagini restano come sono)
      var impronta = JSON.stringify(r);
      if (silenziosa && impronta === ultimaRisposta) return;
      ultimaRisposta = impronta;
      var cambiata = !stato || stato.partita !== r[0][0].partita;
      if (cambiata) riepilogo = null;
      stato = r[0][0];
      appunti = r[1];
      calcolaNoti();
      calcolaSentite(r[0][1]);
      caricaSpesa();
      scriviPartite();
      disegnaBarre();
      disegnaAlbum();
      ridisegnaScheda();
      // le parole dei PNG si richiedono, e il riquadro delle conversazioni della scheda aperta si rifa'
      paroleDi = {};
      paroleLette = {};
      if (aperta !== null && aperta !== 1 && convScheda && el('scheda').open && voceDi(aperta)) {
        convScheda.html = null;
        riempiConversazioni(voceDi(aperta));
      }
      // le conversazioni della partita: il riepilogo (album, vista) e, se e' cambiata la partita, la vista da capo
      if (cambiata && reg.attiva === 'conversazioni') caricaVista(true);
      // (la promessa aspetta anche il riepilogo: chi ha una conversazione e' conosciuto, e #png=N lo puo' aprire)
      return caricaRiepiloghi().then(function () { if (scelta.maiChieste) disegnaAlbum(); });
    }, function (e) {
      if (mio !== caricamento) return;
      if (!silenziosa || !stato) {
        el('stato-album').textContent = 'La partita non si legge adesso (' + e.message + '): si vedono i personaggi senza i vostri incontri. ' +
          'Riprovate fra poco.';
        if (!stato) {
          stato = null;
          calcolaNoti();
          calcolaSentite(null);
          disegnaBarre();
          disegnaAlbum();
        }
      }
    });
  }

  Promise.all([U6.dati('album'), U6.dati('personaggi'), U6.dati('catalogo'), U6.dati('luoghi'), U6.spoilerPronto(),
    U6.dati('reazioni').catch(function () { return null; }), U6.dati('botteghe').catch(function () { return null; }),
    U6.dati('sprite').catch(function () { return null; })])
    .then(function (r) {
      // F6.6: le botteghe per PNG (senza botteghe.json la scheda non ha «Bottega»)
      bottDati = r[6] && Array.isArray(r[6].botteghe) ? r[6] : null;
      bottegheDi = {};
      (bottDati ? bottDati.botteghe : []).forEach(function (b) { if (b && typeof b.png === 'number') bottegheDi[b.png] = b; });
      if (r[7] && r[7].foglio) spriteBott = { tessera: r[7].tessera || {}, foglio: r[7].foglio, lato: +r[7].lato || 16, largo: (+r[7].colonne || 16) * (+r[7].lato || 16) };
      // F6.2: le reazioni per PNG (reazioni.json c'e' dalla F6.2: senza, la scheda non ha «Ti ha parlato di…»)
      reazioniDi = {};
      ((r[5] && Array.isArray(r[5].reazioni)) ? r[5].reazioni : []).forEach(function (x) {
        if (x && x.id && typeof x.npc === 'number') (reazioniDi[x.npc] = reazioniDi[x.npc] || []).push(x);
      });
      album = (r[0] || []).filter(function (v) { return v && typeof v.id === 'number' && v.id >= 2; });
      album.forEach(function (v) { perId[v.id] = v; if (v.dialogo) dialogoId[v.dialogo] = v.id; });
      (r[1] || []).forEach(function (p) { png[p.id] = p; });
      catalogo = r[2] || { quest: [] };
      luoghi = r[3] || [];
      // le dodici citta' nell'ordine di luoghi.json, col nome che usa l'album
      cittaOrdine = luoghi.filter(function (l) { return CITTA_EN.indexOf(l.en) >= 0; }).map(function (l) { return l.nome; });
      preparaMissioni();
      scriviSpoiler();
      return preparaSprite();
    })
    .then(function () {
      pronta = true;
      calcolaNoti();
      return Promise.all([caricaPartita(), caricaPersonali()]);
    })
    .then(function () {
      disegnaAlbum();
      disegnaCompagnia();
      apriDaIndirizzo();
    }, function (e) {
      el('album').innerHTML = '<p class="vuoto">L\'album non si carica: ' + esc(e && e.message || e) + '.</p>';
      el('album').setAttribute('aria-busy', 'false');
    });
}());
