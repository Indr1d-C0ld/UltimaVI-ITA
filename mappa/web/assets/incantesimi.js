/* Incantesimi: il libro di magia del gioco (vista "Libro", un Cerchio per pagina) e il ricettario a elenco con la
   ricerca e i filtri per Cerchio e reagente; sotto, le sillabe e i reagenti (PROGETTO_F5.md 5.5).
   F5.6, proposta 23: la vista "Reagenti", il calcolatore. I reagenti di ogni membro della compagnia li conta api.php
   nella scheda dello stato dal vivo (azione vivo: scheda.membri[].reagenti, oggetto -> quantita', contenitori
   compresi; scheda.inventario dice se l'inventario c'e'), o li scrive il giocatore («A mano»). Le formule sono le
   maschere di magic.lua, cioe' i reagenti del Compendio. Ogni lancio consuma uno di ciascun reagente della maschera, cercato
   nell'inventario di chi lancia (Magic::cast, N:core/magic.cpp:281-292; il conto del libro e'
   SpellView::get_available_spell_count, N:views/spell_view.cpp:300-317: il minimo fra i reagenti della formula). */
(function () {
  'use strict';
  var U6 = window.U6, el = U6.el, esc = U6.esc;

  // i reagenti con le loro tessere (oggetti 65-72, N:core/u6_objects.h), nell'ordine dei filtri
  var TESSERE_REAGENTI = {
    'perla nera': 576, 'muschio sanguigno': 577, 'aglio': 578, 'ginseng': 579,
    'radice di mandragora': 580, 'belladonna': 581, 'seta di ragno': 582, 'cenere sulfurea': 583
  };
  var ROMANI = ['', 'I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII'];
  var ORDINALI = ['', 'Primo', 'Secondo', 'Terzo', 'Quarto', 'Quinto', 'Sesto', 'Settimo', 'Ottavo'];

  // Il libro del gioco. L'ordine degli incantesimi in ogni Cerchio e' quello del motore (magic_init in
  // L:magic.lua, il numero dentro il Cerchio), qui con i nomi inglesi di incantesimi.json ("Magic Lock" e
  // "Mass Invisibility" nel motore sono "Lock" e "Mass Invis").
  var ORDINE_LIBRO = {
    1: ['Create Food', 'Detect Magic', 'Detect Trap', 'Dispel Magic', 'Douse', 'Harm', 'Heal', 'Help', 'Ignite', 'Light'],
    2: ['Infravision', 'Magic Arrow', 'Poison', 'Reappear', 'Sleep', 'Telekinesis', 'Trap', 'Unlock Magic', 'Untrap', 'Vanish'],
    3: ['Curse', 'Dispel Field', 'Fireball', 'Great Light', 'Magic Lock', 'Mass Awaken', 'Mass Sleep', 'Peer', 'Protection', 'Repel Undead'],
    4: ['Animate', 'Conjure', 'Disable', 'Fire Field', 'Great Heal', 'Locate', 'Mass Dispel', 'Poison Field', 'Sleep Field', 'Wind Change'],
    5: ['Energy Field', 'Explosion', 'Insect Swarm', 'Invisibility', 'Lightning', 'Paralyze', 'Pickpocket', 'Reveal', 'Seance', 'X-ray'],
    6: ['Charm', 'Clone', 'Confuse', 'Flame Wind', 'Hail Storm', 'Mass Protect', 'Negate Magic', 'Poison Wind', 'Replicate', 'Web'],
    7: ['Chain Bolt', 'Enchant', 'Energy Wind', 'Fear', 'Gate Travel', 'Kill', 'Mass Curse', 'Mass Invisibility', 'Wing Strike', 'Wizard Eye'],
    8: ['Armageddon', 'Death Wind', 'Eclipse', 'Mass Charm', 'Mass Kill', 'Resurrect', 'Slime', 'Summon', 'Time Stop', 'Tremor']
  };
  // I 33 nomi brevi del libro del gioco (traduzione/scummvm_extra.po, msgctxt "motore/spellbook": nel libro
  // stanno 12 caratteri, N:views/spell_view.cpp:292); gli altri incantesimi hanno nel libro il nome intero.
  var NOMI_BREVI = {
    'Detect Trap': 'Riv. trapp.', 'Dispel Magic': 'Diss. magia', 'Magic Arrow': 'Freccia mag.',
    'Unlock Magic': 'Sblocco mag.', 'Dispel Field': 'Diss. campo', 'Fireball': 'Palla fuoco', 'Magic Lock': 'Blocco mag.',
    'Mass Awaken': 'Risv. massa', 'Mass Sleep': 'Sonno massa', 'Peer': 'Sg. lontano', 'Repel Undead': 'Scacc. morti',
    'Fire Field': 'Campo fuoco', 'Locate': 'Localizzaz.', 'Mass Dispel': 'Diss. massa', 'Poison Field': 'Campo velen.',
    'Sleep Field': 'Campo sonno', 'Energy Field': 'Campo energ.', 'Insect Swarm': 'Sciame ins.',
    'Seance': 'Seduta spir.', 'X-ray': 'V. a raggi X', 'Flame Wind': 'Vento fiamme', 'Mass Protect': 'Prot. massa',
    'Poison Wind': 'Vento velen.', 'Chain Bolt': 'Cat. fulmini', 'Energy Wind': 'Vento energ.',
    'Gate Travel': 'Viagg. port.', 'Mass Curse': 'Maled. massa', 'Mass Invisibility': 'Invis. massa',
    'Wizard Eye': 'Occhio mago', 'Death Wind': 'Vento morte', 'Mass Charm': 'Ammal. massa', 'Mass Kill': 'Morte massa',
    'Summon': 'Evoc. demon.'
  };

  // --- il calcolatore dei reagenti (F5.6, proposta 23) -------------------------------------------------------------
  // i reagenti come li conta il motore: [bit della maschera, oggetto, nome] (magic.lua: MANDRAKE_ROOT 0x01,
  // NIGHTSHADE 0x02, BLACK_PEARL 0x04, BLOOD_MOSS 0x08, SPIDER_SILK 0x10, GARLIC 0x20, GINSENG 0x40, SULFUROUS_ASH 0x80;
  // gli oggetti 65-72 di N:core/u6_objects.h), nell'ordine degli oggetti, come i filtri
  var REAGENTI = [[0x04, 65, 'perla nera'], [0x08, 66, 'muschio sanguigno'], [0x20, 67, 'aglio'], [0x40, 68, 'ginseng'],
    [0x01, 69, 'radice di mandragora'], [0x02, 70, 'belladonna'], [0x10, 71, 'seta di ragno'], [0x80, 72, 'cenere sulfurea']];
  // le maschere dei reagenti di ScummVM (magic_init in L:magic.lua), nell'ordine di ORDINE_LIBRO qui sotto: uguali ai
  // reagenti del Compendio di dati/incantesimi.json (controllato per tutti gli ottanta)
  var MASCHERE = {
    1: [0x61, 0x82, 0x82, 0x60, 0x24, 0x12, 0x50, 0x00, 0x84, 0x80],
    2: [0x82, 0x84, 0x0e, 0x1c, 0x16, 0x0d, 0x12, 0x88, 0x88, 0x2c],
    3: [0xa2, 0x84, 0x84, 0x81, 0xa8, 0x60, 0x52, 0x03, 0xe0, 0xa0],
    4: [0x89, 0x11, 0x13, 0x94, 0x51, 0x02, 0x60, 0x16, 0x54, 0x88],
    5: [0x15, 0x8d, 0x98, 0x0a, 0x85, 0x96, 0x1a, 0x13, 0x9b, 0x81],
    6: [0x16, 0xdb, 0x03, 0x89, 0x0d, 0xe1, 0xa1, 0x8a, 0xda, 0x10],
    7: [0x8d, 0x91, 0x8b, 0x23, 0x85, 0x86, 0xa3, 0x0f, 0x99, 0x9f],
    8: [0x00, 0x8b, 0xab, 0x17, 0x87, 0xf9, 0x0b, 0x39, 0x29, 0x89]
  };
  var LIBRO_INCANTESIMI = 57;      // N:core/u6_objects.h: il libro pronto in mano dice chi lancia
  var TUTTI_NEL_LIBRO = 255;       // l'incantesimo «tutti» di un libro (Magic::spellbook_has_spell)
  var vivo = null;                 // l'ultima risposta di api.php?azione=vivo (all'apertura, poi u6:vivo di cielo.js)
  var calc = {
    fonte: U6.leggi('incantesimi.fonte', 'vivo') === 'mano' ? 'mano' : 'vivo',
    incantatore: U6.leggi('incantesimi.incantatore', null),
    contro: 'compagnia',
    soloLibro: U6.leggi('incantesimi.solo_libro', false) === true
  };
  var mano = U6.leggi('incantesimi.mano', {});
  if (!mano || typeof mano !== 'object') mano = {};
  var spesa = (function (v) {
    return Array.isArray(v) ? v.filter(function (x) { return x && typeof x.en === 'string' && x.n >= 1; }) : [];
  }(U6.leggi('incantesimi.spesa', [])));
  var firmaVivo = '';

  var dati = null, cerchio = U6.leggi('incantesimi.cerchio', 0), reagente = '';
  var vista = ['libro', 'elenco', 'reagenti'].indexOf(U6.leggi('incantesimi.vista', 'libro')) >= 0 ? U6.leggi('incantesimi.vista', 'libro') : 'libro';
  var libro = U6.leggi('incantesimi.libro', null) || {};
  var pagine = {}, significati = {};

  function nomeCerchio(c) { return ORDINALI[c] + ' Cerchio'; }
  function delCerchio(c) { return (c === 8 ? "dell'" : 'del ') + nomeCerchio(c); }

  // i sensi come "Negare/Dissolvere" possono andare a capo dopo la barra
  function conBarre(t) { return esc(t).replace(/\//g, '/<wbr>'); }

  // un reagente in linea col testo: la sua tessera a mezza scala (16 px, l'eccezione del 5.3) e il nome
  function reagenteHtml(r) {
    var t = TESSERE_REAGENTI[r];
    return '<span class="reagente">' + (t ? U6.tesseraHtml(t, 0.5) : '') + '<span>' + esc(r) + '</span></span>';
  }

  // le sillabe della formula col loro senso (solo nella scheda aperta del libro)
  function significatiHtml(formula) {
    var voci = String(formula || '').split(/\s+/).filter(Boolean).map(function (p) {
      var s = significati[p.toLowerCase()];
      return s ? '<li><span class="formula">' + esc(p) + '</span> <span>' + conBarre(s.it) + '</span></li>' : '';
    }).filter(Boolean);
    return voci.length ? '<ul class="significati" aria-label="Il senso delle sillabe">' + voci.join('') + '</ul>' : '';
  }

  // la scheda di un incantesimo: nell'elenco, o aperta accanto al libro (con le tessere dei reagenti a scala 1,
  // il senso delle sillabe e il contorno BluGlo)
  // nella scheda aperta del libro (F5.6): quante volte con i reagenti di chi lancia e con quelli della compagnia
  function contoScheda(s, sc) {
    var m = maschera(s);
    if (m === null) return '';
    if (!reagentiDi(m).length) return '<p class="conto-scheda nota-grigia">Non chiede reagenti: basta la magia.</p>';
    if (!sc) return '';
    var ni = lanci(m, sc.incantatore), nc = lanci(m, sc.compagnia), volte = function (n) { return n === 1 ? 'una volta' : n + ' volte'; };
    if (sc.fonte === 'mano') return '<p class="conto-scheda">' + (ni ? 'Con i reagenti che avete scritto potete lanciarlo ' + volte(ni) :
      'Con i reagenti che avete scritto non potete lanciarlo') + '.</p>';
    return '<p class="conto-scheda">' + (ni ? 'Con i reagenti che porta, ' + esc(sc.chi.nome) + ' può lanciarlo ' + volte(ni) :
      'Con i reagenti che porta, ' + esc(sc.chi.nome) + ' non può lanciarlo') +
      (nc !== ni ? '; con quelli di tutta la compagnia, ' + volte(nc) : '') + '.</p>';
  }

  function schedaHtml(s, aperta, conto) {
    var reagenti;
    if (!s.reagenti.length) reagenti = '<p class="nota-grigia">nessun reagente</p>';
    else if (aperta) {
      reagenti = '<ul class="reagenti grandi" aria-label="Reagenti">' + s.reagenti.map(function (r) {
        var t = TESSERE_REAGENTI[r];
        return '<li>' + (t ? U6.tesseraHtml(t) : '') + '<span>' + esc(U6.maiuscola(r)) + '</span></li>';
      }).join('') + '</ul>';
    } else {
      reagenti = '<p class="reagenti"><span class="nascosto">Reagenti: </span>' + s.reagenti.map(reagenteHtml).join(' ') + '</p>';
    }
    return '<article class="scheda incantesimo' + (aperta ? ' aperto' : '') + '">' +
      '<h3>' + esc(s.nome) + ' <small lang="en">' + esc(s.nome_en) + '</small></h3>' +
      '<p class="formula">' + esc(s.formula) + '</p>' +
      (aperta ? significatiHtml(s.formula) : '') +
      reagenti + (conto || '') +
      '<p>' + esc(s.effetto) + '</p>' +
      (s.nel_compendio === false ? '<p class="nota-grigia">Non compare nel Compendio.</p>' : '') +
      (s.nota ? '<p class="nota-grigia">Nota: ' + esc(s.nota) + '</p>' : '') +
      '</article>';
  }

  // --- la vista a elenco: ricerca e filtri --------------------------------------------------------------------
  function disegna() {
    var q = U6.normalizza(el('cerca-incantesimi').value.trim());
    el('filtro-cerchi').innerHTML = [0, 1, 2, 3, 4, 5, 6, 7, 8].map(function (c) {
      var scelto = c === cerchio;
      return '<button type="button" data-cerchio="' + c + '" aria-pressed="' + scelto + '"' + (scelto ? ' class="attivo"' : '') +
        (c ? ' title="' + nomeCerchio(c) + '">' + ROMANI[c] + '<span class="nascosto"> · ' + nomeCerchio(c) + '</span>' : '>Tutti') +
        '</button>';
    }).join('');
    el('filtro-reagenti').innerHTML = Object.keys(TESSERE_REAGENTI).map(function (r) {
      var scelto = r === reagente;
      return '<button type="button" data-reagente="' + esc(r) + '" aria-pressed="' + scelto + '"' + (scelto ? ' class="attivo"' : '') + '>' +
        reagenteHtml(r) + '</button>';
    }).join('');
    var lista = dati.incantesimi.filter(function (s) {
      if (cerchio && s.cerchio !== cerchio) return false;
      if (reagente && s.reagenti.indexOf(reagente) < 0) return false;
      return !q || U6.normalizza([s.nome, s.nome_en, s.formula, s.effetto, s.reagenti.join(' ')].join(' ')).indexOf(q) >= 0;
    });
    var perCerchio = {};
    lista.forEach(function (s) { (perCerchio[s.cerchio] = perCerchio[s.cerchio] || []).push(s); });
    el('elenco-incantesimi').innerHTML = Object.keys(perCerchio).map(function (c) {
      return '<h2>' + nomeCerchio(+c) + '</h2><div class="griglia-incantesimi">' + perCerchio[c].map(function (s) {
        return schedaHtml(s, false);
      }).join('') + '</div>';
    }).join('') || '<p class="vuoto">Nessun incantesimo corrisponde.</p>';
  }

  // --- la vista "Libro": un Cerchio per pagina, come il libro del gioco (N:views/spell_view.cpp) ----------------
  // le pagine: per ogni Cerchio gli incantesimi nell'ordine del motore; quelli che la tabella non conosce in coda
  function preparaPagine() {
    var perNome = {};
    dati.incantesimi.forEach(function (s) { perNome[s.nome_en] = s; });
    for (var c = 1; c <= 8; c++) {
      var ordine = (ORDINE_LIBRO[c] || []).map(function (n) { return perNome[n]; }).filter(Boolean);
      dati.incantesimi.forEach(function (s) { if (s.cerchio === c && ordine.indexOf(s) < 0) ordine.push(s); });
      pagine[c] = ordine;
    }
  }

  function sceltoInPagina() {
    var voci = pagine[libro.cerchio];
    for (var i = 0; i < voci.length; i++) if (voci[i].nome_en === libro.scelto) return i;
    return 0;
  }

  function disegnaLibro() {
    var c = libro.cerchio, voci = pagine[c], i = sceltoInPagina(), s = voci[i];
    libro.scelto = s ? s.nome_en : '';
    U6.scrivi('incantesimi.libro', { cerchio: c, scelto: libro.scelto });
    var righe = el('libro-righe');
    righe.setAttribute('aria-label', 'Incantesimi ' + delCerchio(c));
    // a destra, come nel libro del gioco, quante volte chi lancia puo' lanciarlo con i reagenti che porta (F5.6): il
    // minimo fra i reagenti della formula; senza reagenti nella formula (Aiuto, Armageddon) 1, come
    // scrive il gioco (contoLibro())
    var sc = scorte();
    righe.innerHTML = voci.map(function (v, j) {
      var breve = NOMI_BREVI[v.nome_en] || v.nome, m = maschera(v), n = sc && m !== null ? contoLibro(m, sc.incantatore) : null;
      var senza = m !== null && !reagentiDi(m).length;
      return '<li role="option" id="libro-voce-' + j + '" data-indice="' + j + '" aria-selected="' + (j === i) + '"' +
        (breve !== v.nome ? ' data-nome="' + esc(v.nome) + '"' : '') + '>' +
        '<span class="breve" aria-hidden="true">' + esc(breve) + '</span><span class="nascosto">' + esc(v.nome) + '</span>' +
        (n !== null ? '<span class="conto-libro' + (n ? '' : ' zero') + '" aria-hidden="true">' + Math.min(n, 99) + '</span><span class="nascosto">, ' +
          (senza ? 'non chiede reagenti' : n === 1 ? '1 lancio' : n + ' lanci') + '</span>' : '') + '</li>';
    }).join('');
    if (s) righe.setAttribute('aria-activedescendant', 'libro-voce-' + i); else righe.removeAttribute('aria-activedescendant');
    el('libro-cerchio').innerHTML = '<span class="romano" aria-hidden="true">' + ROMANI[c] + '</span>' +
      '<span class="parola" aria-hidden="true">Cerchio</span><span class="nascosto">' + nomeCerchio(c) + '</span>';
    el('libro-scheda').innerHTML = s ? schedaHtml(s, true, contoScheda(s, sc)) : '';
    // come nel gioco le frecce spariscono ai due capi del libro; il fuoco passa all'altra
    var prec = el('libro-prec'), succ = el('libro-succ');
    var fuoco = document.activeElement;
    prec.disabled = c <= 1;
    succ.disabled = c >= 8;
    if (fuoco === prec && prec.disabled) succ.focus();
    if (fuoco === succ && succ.disabled) prec.focus();
  }

  // volta pagina; "ultimo" sceglie l'ultimo incantesimo della pagina nuova (salendo dalla prima riga)
  function volta(passo, ultimo) {
    if (!dati) return;
    var c = Math.min(8, Math.max(1, libro.cerchio + passo));
    if (c === libro.cerchio) return;
    libro.cerchio = c;
    libro.scelto = ultimo ? pagine[c][pagine[c].length - 1].nome_en : pagine[c][0].nome_en;
    disegnaLibro();
  }

  function scegli(i) {
    var voci = pagine[libro.cerchio];
    if (!voci[i]) return;
    libro.scelto = voci[i].nome_en;
    disegnaLibro();
  }

  el('libro-prec').addEventListener('click', function () { volta(-1); });
  el('libro-succ').addEventListener('click', function () { volta(1); });
  el('libro-righe').addEventListener('click', function (e) {
    var li = e.target.closest('[data-indice]');
    if (li) scegli(+li.dataset.indice);
  });
  // la tastiera come nel gioco: su e giu' scelgono (oltre i capi della pagina si volta), destra e sinistra
  // voltano pagina; in piu' Pag su e Pag giu' voltano, Inizio e Fine vanno al primo e all'ultimo
  el('libro-righe').addEventListener('keydown', function (e) {
    if (!dati || e.altKey || e.ctrlKey || e.metaKey) return;
    var i = sceltoInPagina(), n = pagine[libro.cerchio].length;
    switch (e.key) {
      case 'ArrowUp': if (i > 0) scegli(i - 1); else volta(-1, true); break;
      case 'ArrowDown': if (i < n - 1) scegli(i + 1); else volta(1); break;
      case 'ArrowLeft': case 'PageUp': volta(-1); break;
      case 'ArrowRight': case 'PageDown': volta(1); break;
      case 'Home': scegli(0); break;
      case 'End': scegli(n - 1); break;
      default: return;
    }
    e.preventDefault();
  });

  // --- il calcolatore dei reagenti (proposta 23) ------------------------------------------------------------------
  var perEn = {}, numeroDi = {};     // nome inglese -> incantesimo; nome inglese -> numero (inc) del motore
  function preparaCalcolo() {
    dati.incantesimi.forEach(function (s) { perEn[s.nome_en] = s; });
    Object.keys(ORDINE_LIBRO).forEach(function (c) {
      ORDINE_LIBRO[c].forEach(function (n, i) { numeroDi[n] = (c - 1) * 16 + i; });
    });
  }
  // la maschera dei reagenti di un incantesimo (null se il libro del gioco non lo conosce)
  function maschera(s) {
    var c = ORDINE_LIBRO[s.cerchio], i = c ? c.indexOf(s.nome_en) : -1;
    if (i < 0) return null;
    return MASCHERE[s.cerchio][i];
  }
  function reagentiDi(m) { return REAGENTI.filter(function (r) { return m & r[0]; }); }

  // i membri della compagnia con i reagenti, dalla scheda dello stato dal vivo; null se lo stato non li porta (niente
  // gioco, una scheda senza inventario). reagenti: oggetto -> quantita'
  function membri() {
    var sc = vivo && vivo.scheda;
    if (!sc || !Array.isArray(sc.membri) || !sc.inventario) return null;
    var out = sc.membri.filter(function (m) { return m && typeof m.n === 'number'; }).map(function (m) {
      var r = {};
      REAGENTI.forEach(function (x) {
        var v = m.reagenti && m.reagenti[String(x[1])];
        r[x[1]] = typeof v === 'number' && v > 0 ? Math.floor(v) : 0;
      });
      var libro = Array.isArray(m.indossati) && m.indossati.some(function (o) { return o && o.obj === LIBRO_INCANTESIMI; });
      return { n: m.n, nome: m.nome || ('n. ' + m.n), reagenti: r, libro: libro, pm: m.pm, pmmax: m.pmmax, senza: m.reagenti == null };
    });
    return out.length ? out : null;
  }
  // chi lancia: quello scelto (se e' ancora nella compagnia), se no chi ha il libro in mano, se no l'Avatar, se no il primo
  function incantatore(ms) {
    var scelto = ms.filter(function (m) { return m.n === calc.incantatore; })[0];
    return scelto || ms.filter(function (m) { return m.libro; })[0] || ms.filter(function (m) { return m.n === 1; })[0] || ms[0];
  }
  function quantiAMano(obj) { var v = +mano[obj]; return v > 0 ? Math.min(99999, Math.floor(v)) : 0; }
  // le scorte: { fonte: 'mano' | 'vivo', compagnia: {obj: n}, incantatore: {obj: n}, chi, membri } o null
  function scorte() {
    var r;
    if (calc.fonte === 'mano') {
      r = {};
      REAGENTI.forEach(function (x) { r[x[1]] = quantiAMano(x[1]); });
      return { fonte: 'mano', compagnia: r, incantatore: r, chi: null, membri: null };
    }
    var ms = membri();
    if (!ms) return null;
    var tot = {};
    REAGENTI.forEach(function (x) { tot[x[1]] = ms.reduce(function (a, m) { return a + m.reagenti[x[1]]; }, 0); });
    var chi = incantatore(ms);
    return { fonte: 'vivo', compagnia: tot, incantatore: chi.reagenti, chi: chi, membri: ms };
  }
  // quante volte: il minimo fra i reagenti della formula (null: senza reagenti, il motore non ne chiede)
  function lanci(m, scorta) {
    var rs = reagentiDi(m);
    if (!rs.length) return null;
    return Math.min.apply(null, rs.map(function (r) { return scorta[r[1]] || 0; }));
  }
  // il numero che il libro del gioco scrive accanto all'incantesimo (SpellView::get_available_spell_count,
  // N:views/spell_view.cpp:300-302): quante volte bastano i reagenti, e 1 per quelli che non ne chiedono (Aiuto e
  // Armageddon)
  function contoLibro(m, scorta) { var n = lanci(m, scorta); return n === null ? 1 : n; }
  // gli incantesimi nei libri della compagnia (stato.libro, numeri del motore); null se lo stato non lo dice
  function nelLibro() {
    var l = vivo && vivo.stato && vivo.stato.libro;
    if (!Array.isArray(l)) return null;
    var tutti = l.indexOf(TUTTI_NEL_LIBRO) >= 0, si = {};
    Object.keys(numeroDi).forEach(function (n) { if (tutti || l.indexOf(numeroDi[n]) >= 0) si[n] = true; });
    return si;
  }

  function tesseraReagente(r, titolo) { return U6.tesseraHtml(TESSERE_REAGENTI[r[2]], 0.5, titolo || r[2]); }
  // il numero di una cella della tabella dei lanci; senza: l'incantesimo non chiede reagenti (1, come nel libro del gioco)
  var SENZA_REAGENTI = ' title="Non chiede reagenti: il libro del gioco scrive 1"';
  function numeroLanci(n, senza) { return senza ? '1<span class="nascosto"> (non chiede reagenti)</span>' : String(n); }

  // la riga di stato: da dove vengono i numeri, e le avvertenze (comodita' «Reagenti di compagnia»)
  function scriviStato(sc) {
    var t = [], st = vivo && vivo.stato;
    if (calc.fonte === 'mano') t.push('Le quantità le scrivete voi nella scorta qui sotto: valgono per la compagnia e per chi lancia.');
    else if (!st) t.push('Lo stato dal vivo non c\'è ancora: arriva a gioco acceso. Intanto potete scrivere le quantità «A mano».');
    else if (!sc) {
      t.push('Lo stato dal vivo non porta l\'inventario di ciascuno: scrivete le quantità «A mano».');
    } else {
      t.push('Dal gioco' + (vivo.attivo ? ', acceso adesso' : ' (ultimo stato noto: il gioco non è acceso)') + '.');
      var com = st.comodita;
      if (com && (com.reagenti_compagnia === 1 || com.reagenti_compagnia === true)) {
        t.push('Con la comodità «Reagenti di compagnia» accesa chi lancia prende quello che gli manca da un compagno accanto: se state vicini vale la colonna della compagnia.');
      }
    }
    el('stato-reagenti').textContent = t.join(' ');
  }

  function premi(gruppo, attr, valore) {
    el(gruppo).querySelectorAll('[' + attr + ']').forEach(function (b) {
      var si = b.getAttribute(attr) === valore;
      b.setAttribute('aria-pressed', String(si));
      b.classList.toggle('attivo', si);
    });
  }

  function disegnaControlli(sc) {
    premi('scelta-fonte', 'data-fonte', calc.fonte);
    premi('scelta-contro', 'data-contro', calc.contro);
    var sel = el('incantatore'), ms = sc && sc.membri;
    el('riga-incantatore').hidden = !ms;
    if (ms) {
      var opzioni = ms.map(function (m) {
        return '<option value="' + m.n + '">' + esc(m.nome) + (m.libro ? ' (libro in mano)' : '') + '</option>';
      }).join('');
      if (sel.dataset.opzioni !== opzioni) { sel.innerHTML = opzioni; sel.dataset.opzioni = opzioni; }
      sel.value = String(sc.chi.n);
    }
    var libro = nelLibro();
    el('solo-libro').disabled = !libro;
    el('solo-libro').checked = !!libro && calc.soloLibro;
  }

  // la scorta: un reagente per riga; dal gioco una colonna per membro (chi lancia segnato) e il totale, a mano un campo
  function disegnaScorta(sc) {
    var t = el('scorta'), html;
    if (calc.fonte === 'mano') {
      // i campi non si riscrivono mentre si scrive (il fuoco resterebbe a meta')
      if (t.dataset.modo === 'mano') return;
      t.dataset.modo = 'mano';
      html = '<caption class="nascosto">La scorta dei reagenti, a mano</caption><thead><tr><th scope="col">Reagente</th>' +
        '<th scope="col" class="numero">Quanti</th></tr></thead><tbody>' + REAGENTI.map(function (r) {
          return '<tr><th scope="row" class="nome-reagente">' + tesseraReagente(r, '') + '<span>' + esc(U6.maiuscola(r[2])) + '</span></th>' +
            '<td class="numero"><input type="number" class="quanti-a-mano" data-obj="' + r[1] + '" min="0" max="99999" step="1" inputmode="numeric" value="' +
            quantiAMano(r[1]) + '" aria-label="' + esc(U6.maiuscola(r[2]) + ': quanti') + '"></td></tr>';
        }).join('') + '</tbody>';
      t.innerHTML = html;
      return;
    }
    t.dataset.modo = 'vivo';
    if (!sc) { t.innerHTML = '<tbody><tr><td class="vuoto">Nessuna scorta da mostrare.</td></tr></tbody>'; return; }
    html = '<caption class="nascosto">La scorta dei reagenti di ogni membro della compagnia</caption><thead><tr><th scope="col">Reagente</th>' +
      sc.membri.map(function (m) {
        var lancia = m === sc.chi;
        return '<th scope="col" class="numero' + (lancia ? ' chi-lancia' : '') + '"' + (lancia ? ' title="Chi lancia"' : '') + '>' + esc(m.nome) +
          (lancia ? '<span class="nascosto"> (chi lancia)</span>' : '') + '</th>';
      }).join('') + '<th scope="col" class="numero totale">Compagnia</th></tr></thead><tbody>' +
      REAGENTI.map(function (r) {
        return '<tr><th scope="row" class="nome-reagente">' + tesseraReagente(r, '') + '<span>' + esc(U6.maiuscola(r[2])) + '</span></th>' +
          sc.membri.map(function (m) {
            var n = m.reagenti[r[1]];
            return '<td class="numero' + (m === sc.chi ? ' chi-lancia' : '') + (n ? '' : ' zero') + '">' + n + '</td>';
          }).join('') + '<td class="numero totale' + (sc.compagnia[r[1]] ? '' : ' zero') + '">' + sc.compagnia[r[1]] + '</td></tr>';
      }).join('') + '</tbody>';
    t.innerHTML = html;
  }

  // quante volte, per Cerchio: nome, reagenti della formula (quelli che mancano a chi lancia, segnati), compagnia, chi lancia
  function disegnaLanci(sc) {
    var libro = calc.soloLibro ? nelLibro() : null, inLibro = nelLibro();
    var chi = sc ? (sc.chi ? sc.chi.nome : 'A mano') : 'Chi lancia';
    var corpo = '';
    for (var c = 1; c <= 8; c++) {
      var righe = pagine[c].filter(function (s) { return !libro || libro[s.nome_en]; }).map(function (s) {
        var m = maschera(s);
        if (m === null) return '';
        var rs = reagentiDi(m);
        var nc = sc ? lanci(m, sc.compagnia) : null, ni = sc ? lanci(m, sc.incantatore) : null, senza = !rs.length;
        var manca = sc ? rs.filter(function (r) { return !(sc.incantatore[r[1]] > 0); }) : [];
        var tessere = rs.length ? rs.map(function (r) {
          var no = sc && !(sc.incantatore[r[1]] > 0);
          return '<span class="reagente-formula' + (no ? ' manca' : '') + '">' + tesseraReagente(r, U6.maiuscola(r[2]) + (no ? ': ' + (sc.fonte === 'mano' ? 'non ne avete' : 'non ne ha chi lancia') : '')) + '</span>';
        }).join('') : '<span class="spento">nessuno</span>';
        return '<tr' + (nc === 0 && ni === 0 ? ' class="impossibile"' : '') + '><th scope="row" class="nome-incantesimo"><span class="nome">' + esc(s.nome) + '</span>' +
          (inLibro && inLibro[s.nome_en] ? ' <span class="bollo nel-libro">nel libro</span>' : '') + '</th>' +
          '<td class="formula-reagenti">' + tessere + (manca.length && sc && sc.fonte === 'vivo' ? '<span class="nascosto">; chi lancia (' + esc(chi) + ') non ha: ' +
            esc(manca.map(function (r) { return r[2]; }).join(', ')) + '</span>' : '') + '</td>' +
          '<td class="numero' + (nc === 0 ? ' zero' : '') + '"' + (senza && sc ? SENZA_REAGENTI : '') + '>' + (sc ? numeroLanci(nc, senza) : 'n.d.') + '</td>' +
          (sc && sc.fonte === 'mano' ? '' : '<td class="numero' + (ni === 0 ? ' zero' : '') + '"' + (senza && sc ? SENZA_REAGENTI : '') + '>' +
            (sc ? numeroLanci(ni, senza) : 'n.d.') + '</td>') + '</tr>';
      }).join('');
      if (righe) corpo += '<tbody><tr class="riga-cerchio"><th scope="rowgroup" colspan="' + (sc && sc.fonte === 'mano' ? 3 : 4) + '">' + nomeCerchio(c) + '</th></tr>' + righe + '</tbody>';
    }
    el('lanci').innerHTML = corpo ? '<div class="scorre"><table class="tabella-scheda tabella-lanci"><caption class="nascosto">Quante volte potete lanciare ogni incantesimo</caption><thead><tr><th scope="col">Incantesimo</th><th scope="col">Reagenti</th>' +
      (sc && sc.fonte === 'mano' ? '<th scope="col" class="numero">Lanci</th>' :
        '<th scope="col" class="numero">Compagnia</th><th scope="col" class="numero">' + esc(chi) + '</th>') + '</tr></thead>' + corpo + '</table></div>' :
      '<p class="vuoto">Nel vostro libro non c\'è ancora nessun incantesimo.</p>';
  }

  // la lista della spesa: gli incantesimi scelti con i lanci voluti, e il conto dei reagenti contro la scorta scelta
  function disegnaSpesa(sc, soloConto) {
    var sel = el('spesa-incantesimo');
    if (!sel.options.length) {
      sel.innerHTML = Object.keys(pagine).map(function (c) {
        return '<optgroup label="' + nomeCerchio(+c) + '">' + pagine[c].map(function (s) {
          return '<option value="' + esc(s.nome_en) + '">' + esc(s.nome) + '</option>';
        }).join('') + '</optgroup>';
      }).join('');
    }
    var voci = spesa.filter(function (v) { return perEn[v.en]; });
    if (!soloConto) el('lista-spesa').innerHTML = voci.map(function (v, i) {
      var s = perEn[v.en], rs = reagentiDi(maschera(s) || 0);
      return '<li class="voce-spesa"><span class="nome-spesa">' + esc(s.nome) + '</span>' +
        '<span class="reagenti-spesa">' + (rs.length ? rs.map(function (r) { return tesseraReagente(r); }).join('') : '<span class="nota-grigia">nessun reagente</span>') + '</span>' +
        '<label class="lanci-spesa"><span class="nascosto">Lanci di ' + esc(s.nome) + '</span><input type="number" class="lanci-voce" data-indice="' + i +
        '" min="1" max="999" step="1" inputmode="numeric" value="' + v.n + '"></label>' +
        '<button type="button" class="come-link togli-spesa" data-indice="' + i + '" aria-label="' + esc('Togli ' + s.nome + ' dalla lista') + '">togli</button></li>';
    }).join('');
    var t = el('conto-spesa');
    if (!voci.length) {
      t.innerHTML = '<tbody><tr><td class="vuoto">La lista è vuota.</td></tr></tbody>';
      el('punti-spesa').textContent = '';
      el('scelta-contro').closest('.contro-chi').hidden = true;
      return;
    }
    el('scelta-contro').closest('.contro-chi').hidden = !(sc && sc.fonte === 'vivo');
    var servono = {}, pm = 0;
    voci.forEach(function (v) {
      var s = perEn[v.en];
      reagentiDi(maschera(s) || 0).forEach(function (r) { servono[r[1]] = (servono[r[1]] || 0) + v.n; });
      pm += v.n * s.cerchio;
    });
    var avete = sc ? (calc.contro === 'incantatore' || sc.fonte === 'mano' ? sc.incantatore : sc.compagnia) : null;
    var righe = REAGENTI.filter(function (r) { return servono[r[1]]; }).map(function (r) {
      var a = avete ? avete[r[1]] || 0 : null, mancano = Math.max(0, servono[r[1]] - (a || 0));
      return '<tr><th scope="row" class="nome-reagente">' + tesseraReagente(r, '') + '<span>' + esc(U6.maiuscola(r[2])) + '</span></th>' +
        '<td class="numero">' + servono[r[1]] + '</td><td class="numero">' + (a === null ? 'n.d.' : a) + '</td>' +
        '<td class="numero' + (mancano ? ' da-comprare' : ' zero') + '">' + mancano + '</td></tr>';
    }).join('');
    var chi = sc && sc.chi;
    t.innerHTML = '<caption class="nascosto">Il conto della lista della spesa</caption><thead><tr><th scope="col">Reagente</th><th scope="col" class="numero">Servono</th>' +
      '<th scope="col" class="numero">Avete</th><th scope="col" class="numero">Da comprare</th></tr></thead><tbody>' +
      (righe || '<tr><td colspan="4" class="vuoto">Questi incantesimi non chiedono reagenti.</td></tr>') + '</tbody>';
    // fuori dalla tabella: un testo in Lettura in una cella renderebbe frazionarie le colonne, e i numeri sfumerebbero
    el('punti-spesa').textContent = 'Servono anche ' + pm + ' punti magia in tutto (uno per Cerchio a ogni lancio)' +
      (chi && typeof chi.pm === 'number' ? ': ' + chi.nome + ' ne ha ' + chi.pm + (typeof chi.pmmax === 'number' ? ' su ' + chi.pmmax : '') : '') + '.';
  }

  function disegnaCalcolo() {
    if (!dati) return;
    var sc = scorte();
    scriviStato(sc);
    disegnaControlli(sc);
    disegnaScorta(sc);
    disegnaLanci(sc);
    disegnaSpesa(sc);
  }

  // lo stato dal vivo: si ridisegna se cambia cio' che il calcolatore guarda
  function nuovoVivo(r) {
    if (!r || !r.stato) return;
    vivo = r;
    var f = JSON.stringify([r.attivo, r.stato.libro, r.stato.comodita, r.scheda && r.scheda.inventario,
      r.scheda && Array.isArray(r.scheda.membri) ? r.scheda.membri.map(function (m) { return [m.n, m.nome, m.reagenti, m.indossati, m.pm, m.pmmax]; }) : null]);
    if (f === firmaVivo) return;
    firmaVivo = f;
    if (!dati) return;
    disegnaCalcolo();
    disegnaLibro();
  }

  el('scelta-fonte').addEventListener('click', function (e) {
    var b = e.target.closest('[data-fonte]');
    if (!b || b.dataset.fonte === calc.fonte) return;
    calc.fonte = b.dataset.fonte;
    U6.scrivi('incantesimi.fonte', calc.fonte);
    disegnaCalcolo();
    disegnaLibro();
  });
  el('scelta-contro').addEventListener('click', function (e) {
    var b = e.target.closest('[data-contro]');
    if (!b) return;
    calc.contro = b.dataset.contro;
    disegnaCalcolo();
  });
  el('incantatore').addEventListener('change', function () {
    calc.incantatore = +this.value;
    U6.scrivi('incantesimi.incantatore', calc.incantatore);
    disegnaCalcolo();
    disegnaLibro();
  });
  el('solo-libro').addEventListener('change', function () {
    calc.soloLibro = this.checked;
    U6.scrivi('incantesimi.solo_libro', calc.soloLibro);
    disegnaLanci(scorte());
  });
  // le quantita' a mano: si salvano e si rifanno i conti, senza riscrivere i campi
  el('scorta').addEventListener('input', function (e) {
    var i = e.target.closest('input.quanti-a-mano');
    if (!i) return;
    var v = Math.floor(+i.value);
    mano[i.dataset.obj] = v > 0 ? Math.min(99999, v) : 0;
    U6.scrivi('incantesimi.mano', mano);
    var sc = scorte();
    disegnaLanci(sc);
    disegnaSpesa(sc);
    disegnaLibro();
  });
  function salvaSpesa() { U6.scrivi('incantesimi.spesa', spesa); }
  el('form-spesa').addEventListener('submit', function (e) {
    e.preventDefault();
    var en = el('spesa-incantesimo').value, n = Math.floor(+el('spesa-lanci').value);
    if (!perEn[en] || !(n >= 1)) return;
    n = Math.min(999, n);
    var gia = spesa.filter(function (v) { return v.en === en; })[0];
    if (gia) gia.n = Math.min(999, gia.n + n); else spesa.push({ en: en, n: n });
    salvaSpesa();
    disegnaSpesa(scorte());
  });
  el('lista-spesa').addEventListener('click', function (e) {
    var b = e.target.closest('button.togli-spesa');
    if (!b) return;
    var voci = spesa.filter(function (v) { return perEn[v.en]; }), v = voci[+b.dataset.indice];
    spesa = spesa.filter(function (x) { return x !== v; });
    salvaSpesa();
    disegnaSpesa(scorte());
    // il pulsante e' sparito: il fuoco torna sulla scelta dell'incantesimo
    el('spesa-incantesimo').focus();
  });
  // i lanci di una voce: si rifa' solo il conto (la lista resta com'e', il campo non perde il fuoco)
  el('lista-spesa').addEventListener('input', function (e) {
    var i = e.target.closest('input.lanci-voce');
    if (!i) return;
    var voci = spesa.filter(function (v) { return perEn[v.en]; }), v = voci[+i.dataset.indice], n = Math.floor(+i.value);
    if (!v || !(n >= 1)) return;
    v.n = Math.min(999, n);
    salvaSpesa();
    disegnaSpesa(scorte(), true);
  });
  document.addEventListener('u6:vivo', function (e) { nuovoVivo(e.detail); });

  // --- le due viste, come schede ----------------------------------------------------------------------------
  var VISTE = { libro: ['scheda-libro', 'vista-libro'], elenco: ['scheda-elenco', 'vista-elenco'], reagenti: ['scheda-reagenti', 'vista-reagenti'] };
  var ORDINE_VISTE = ['libro', 'elenco', 'reagenti'];

  function mostraVista(v, fuoco) {
    vista = v;
    U6.scrivi('incantesimi.vista', v);
    Object.keys(VISTE).forEach(function (k) {
      var tab = el(VISTE[k][0]), sel = k === v;
      tab.setAttribute('aria-selected', String(sel));
      tab.tabIndex = sel ? 0 : -1;
      el(VISTE[k][1]).classList.toggle('fuori', !sel);
      if (sel && fuoco) tab.focus();
    });
  }

  document.querySelector('.viste').addEventListener('click', function (e) {
    var tab = e.target.closest('[role="tab"]');
    if (tab) mostraVista(tab.id.replace('scheda-', ''), false);
  });
  document.querySelector('.viste').addEventListener('keydown', function (e) {
    var n = ORDINE_VISTE.length, i = ORDINE_VISTE.indexOf(vista);
    if (e.key === 'ArrowRight') i = (i + 1) % n;
    else if (e.key === 'ArrowLeft') i = (i + n - 1) % n;
    else if (e.key === 'Home') i = 0;
    else if (e.key === 'End') i = n - 1;
    else return;
    e.preventDefault();
    mostraVista(ORDINE_VISTE[i], true);
  });

  el('filtro-cerchi').addEventListener('click', function (e) {
    var b = e.target.closest('[data-cerchio]');
    if (!b) return;
    cerchio = +b.dataset.cerchio;
    U6.scrivi('incantesimi.cerchio', cerchio);
    disegna();
    el('filtro-cerchi').querySelector('[data-cerchio="' + cerchio + '"]').focus();
  });
  el('filtro-reagenti').addEventListener('click', function (e) {
    var b = e.target.closest('[data-reagente]');
    if (!b) return;
    var r = b.dataset.reagente;
    reagente = reagente === r ? '' : r;
    disegna();
    el('filtro-reagenti').querySelector('[data-reagente="' + r + '"]').focus();
  });
  el('cerca-incantesimi').addEventListener('input', disegna);

  mostraVista(vista, false);

  U6.dati('incantesimi').then(function (d) {
    dati = d;
    d.sillabe.forEach(function (s) { significati[s.sillaba.toLowerCase()] = s; });
    el('sillabe').innerHTML = d.sillabe.map(function (s) {
      return '<div class="sillaba"><strong class="formula">' + esc(s.sillaba) + '</strong><span>' + conBarre(s.it) + '</span>' +
        '<small lang="en">' + conBarre(s.en) + '</small></div>';
    }).join('');
    el('reagenti').innerHTML = d.reagenti.map(function (r) {
      var t = TESSERE_REAGENTI[r.nome];
      return '<article class="scheda reagente-scheda"><h3>' + (t ? U6.tesseraHtml(t) : '') + '<span>' + esc(U6.maiuscola(r.nome)) + '</span></h3>' +
        String(r.testo || '').split(/\n\s*\n/).map(function (p) { return '<p>' + esc(p) + '</p>'; }).join('') + '</article>';
    }).join('');
    preparaPagine();
    preparaCalcolo();
    libro.cerchio = Math.min(8, Math.max(1, +libro.cerchio || 1));
    disegnaLibro();
    disegna();
    disegnaCalcolo();
  }).catch(function (e) {
    if (window.console) console.error(e);
    el('libro-scheda').innerHTML = el('elenco-incantesimi').innerHTML = el('lanci').innerHTML =
      '<p class="vuoto">Il ricettario non si è potuto leggere.</p>';
  });
  // lo stato dal vivo, subito (poi ogni 20 secondi con u6:vivo): i reagenti della compagnia e il libro
  U6.api('vivo').then(function (r) { if (r && r.stato && !vivo) nuovoVivo(r); }).catch(function () { /* senza: «A mano» */ });
}());
