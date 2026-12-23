/* Il leggio (leggio.php, onda 4): la pagina per il telefono o il tablet accanto allo schermo. Chiede ogni due secondi
   api.php?azione=leggio (inc/api_leggio.php), una risposta sola gia' filtrata col livello di spoiler, e ridisegna solo
   cio' che e' cambiato: la carta intorno alla compagnia, l'ora e il cielo (cielo.js, lune.js), i punti vita, i pannelli.
   A gioco spento chiede ogni quindici secondi; a scheda nascosta si ferma. Non scrive mai sul server: dalla rete di casa
   il portiere (mappa/rete.py) non lo permetterebbe, e un'altra richiesta riceverebbe 403.

   Lo schermo acceso. Il browser concede la Screen Wake Lock API solo a una pagina sicura (localhost o HTTPS): sul
   telefono, con http://192.168.x.y, non c'e'. Il ripiego e' un filmato muto preso da un canvas di un pixel
   (captureStream): Chromium tiene acceso lo schermo finche' un filmato cosi' va su una pagina visibile
   (third_party/blink, html/media/video_wake_lock.cc). Dove non c'e' nemmeno quello (Safari) la pagina lo dice, e spiega
   come allungare lo spegnimento dalle impostazioni del telefono. */
(function () {
  'use strict';

  var el = U6.el, esc = U6.esc;
  var ACCESO = 2000, SPENTO = 15000;                  // ms fra una richiesta e l'altra
  var ATTESA = 12000;                                 // ms per una risposta
  var ANNUNCIO = 9000;                                // ms per cui resta un traguardo o un passo nuovo
  var CASELLA = 16, TESSERA = 256;                    // pixel di gioco: una casella, un quadro della carta allo zoom 6
  var ORLO = 5;                                       // caselle «intraviste» intorno alle zone gia' viste (esplorata.js)
  var T_TRAGUARDO = 592, T_PASSO = 691;
  var CONTORNO = '#000000', ORO = '#ffcb14', FERMO = '#aaaaaa';     // 00, 36, 07

  var ultima = null, timer = 0, falliti = 0, vistaNovita = null, letteNovita = null;
  var html = {};                                      // cio' che ogni elemento mostra: si riscrive solo se cambia
  function riscrivi(id, h) {
    if (html[id] === h) return false;
    html[id] = h;
    el(id).innerHTML = h;
    return true;
  }
  function plurale(n, uno, tanti) { return n === 1 ? uno : n + ' ' + tanti; }

  // --- la carta ---------------------------------------------------------------------------------------------------
  // Un canvas a pixel dello schermo interi, col passo dell'Avatar al centro: i quadri dello zoom 6 (16 pixel per
  // casella), le figure coi loro pezzi, il velo dello spoiler «Nessuno». I nomi dei luoghi sono testo sopra il canvas
  var SCALE = [1, 2, 3, 4], scala = SCALE.indexOf(U6.leggi('leggio.scala', 2)) >= 0 ? U6.leggi('leggio.scala', 2) : 2;
  var fogli = [U6.immagine('sprite'), U6.immagine('icone')].map(function (src) {
    var i = new Image();
    i.onload = function () { figure = {}; disegnaCarta(); };
    i.src = src;
    return i;
  });
  var quadri = {}, quantiQuadri = 0, figure = {};
  function pronta(i) { return i.complete && i.naturalWidth > 0; }
  function quadro(z, x, y) {
    var lato = z === 0 ? 64 : 16;                     // la superficie ha 64 x 64 quadri, gli altri livelli 16 x 16
    if (x < 0 || y < 0 || x >= lato || y >= lato) return null;
    var k = z + '/6/' + x + '/' + y;
    if (!quadri[k]) {
      if (quantiQuadri > 96) { quadri = {}; quantiQuadri = 0; }
      quantiQuadri++;
      quadri[k] = new Image();
      quadri[k].onload = chiediDisegno;
      quadri[k].src = 'tessere/' + k + '.png';
    }
    return quadri[k];
  }
  // la figura a 1x col contorno: nero per tutti, l'Avatar anche l'anello d'oro (grigio a gioco spento)
  function tela(f, anello) {
    var k = JSON.stringify(f.figura) + anello;
    if (figure[k]) return figure[k];
    var b = anello ? 2 : 1, x0 = 0, y0 = 0, x1 = 0, y1 = 0;
    f.figura.forEach(function (p) { x0 = Math.min(x0, p[3]); y0 = Math.min(y0, p[4]); x1 = Math.max(x1, p[3]); y1 = Math.max(y1, p[4]); });
    var s = document.createElement('canvas'), c = s.getContext('2d');
    s.width = (x1 - x0 + 1) * CASELLA; s.height = (y1 - y0 + 1) * CASELLA;
    f.figura.forEach(function (p) {
      if (pronta(fogli[p[0]])) c.drawImage(fogli[p[0]], p[1], p[2], CASELLA, CASELLA, (p[3] - x0) * CASELLA, (p[4] - y0) * CASELLA, CASELLA, CASELLA);
    });
    var t = document.createElement('canvas'), d = t.getContext('2d');
    t.width = s.width + 2 * b; t.height = s.height + 2 * b;
    var sagoma = function (colore, r) {
      var o = document.createElement('canvas'), oc = o.getContext('2d');
      o.width = s.width; o.height = s.height;
      oc.drawImage(s, 0, 0);
      oc.globalCompositeOperation = 'source-in';
      oc.fillStyle = colore;
      oc.fillRect(0, 0, o.width, o.height);
      for (var y = -r; y <= r; y++) for (var x = -r; x <= r; x++) if (Math.abs(x) + Math.abs(y) <= r) d.drawImage(o, b + x, b + y);
    };
    sagoma(CONTORNO, b);
    if (anello) sagoma(anello, 1);
    d.drawImage(s, b, b);
    return (figure[k] = { img: t, dx: x0 * CASELLA - b, dy: y0 * CASELLA - b });
  }
  function colore(nome) { return getComputedStyle(document.documentElement).getPropertyValue(nome).trim(); }

  var disegnoChiesto = 0;
  function chiediDisegno() {
    if (!disegnoChiesto) disegnoChiesto = requestAnimationFrame(function () { disegnoChiesto = 0; disegnaCarta(); });
  }
  function disegnaCarta() {
    var tl = el('carta'), r = tl.getBoundingClientRect(), d = window.devicePixelRatio || 1;
    var w = Math.round(r.width * d), h = Math.round(r.height * d), c = tl.getContext('2d');
    if (!w || !h) return;
    if (tl.width !== w || tl.height !== h) { tl.width = w; tl.height = h; }
    c.imageSmoothingEnabled = false;
    c.fillStyle = CONTORNO;
    c.fillRect(0, 0, w, h);
    var st = ultima && ultima.stato, nomi = '';
    if (st) {
      // quanti pixel dello schermo vale un pixel di gioco: la scala scelta per un px CSS, arrotondata a un intero
      var p = Math.max(1, Math.round(scala * d)), cas = CASELLA * p, quad = TESSERA * p;
      var ox = Math.floor(w / 2) - st.x * cas - cas / 2, oy = Math.floor(h / 2) - st.y * cas - cas / 2;
      for (var qy = Math.floor(-oy / quad); qy * quad + oy < h; qy++) {
        for (var qx = Math.floor(-ox / quad); qx * quad + ox < w; qx++) {
          var q = quadro(st.z, qx, qy);
          if (q && pronta(q)) c.drawImage(q, ox + qx * quad, oy + qy * quad, quad, quad);
        }
      }
      if (ultima.carta.velo) velo(c, ultima.carta.velo, ox, oy, cas, p, w, h);
      ultima.carta.figure.forEach(function (f) {
        var t = tela(f, f.chi === 'avatar' ? (ultima.attivo ? ORO : FERMO) : '');
        c.drawImage(t.img, ox + f.x * cas + t.dx * p, oy + f.y * cas + t.dy * p, t.img.width * p, t.img.height * p);
      });
      // i nomi: sotto la casella del luogo, a pixel interi dello schermo; solo quelli che si vedono
      nomi = ultima.carta.luoghi.map(function (l) {
        var x = ox + l.x * cas, y = oy + (l.y + 1) * cas;
        if (x < -4 * cas || y < 0 || x > w || y > h) return '';
        return '<span style="left:' + x / d + 'px;top:' + y / d + 'px">' + esc(l.nome) + '</span>';
      }).join('');
      tl.setAttribute('aria-label', 'La carta intorno a voi: siete ' + (st.dove || 'in ' + st.luogo));
    }
    riscrivi('nomi-carta', nomi);
  }
  // spoiler «Nessuno»: la carta dove non siete mai stati e' coperta; per cinque caselle, quante se ne vedono dal centro
  // dello schermo del gioco, a retino
  function velo(c, viste, ox, oy, cas, p, w, h) {
    var vista = {};
    viste.forEach(function (v) { vista[v[0] + ',' + v[1]] = true; });
    var e = function (x, y) { return vista[(x >> 3) + ',' + (y >> 3)] === true; };
    var retino = document.createElement('canvas'), rc = retino.getContext('2d'), tinta = colore('--carta');
    retino.width = retino.height = 2 * p;
    rc.fillStyle = tinta;
    rc.fillRect(0, 0, p, p); rc.fillRect(p, p, p, p);
    var motivo = c.createPattern(retino, 'repeat');
    c.save();
    c.translate(ox % (2 * p), oy % (2 * p));
    var tx = ox - ox % (2 * p), ty = oy - oy % (2 * p);
    for (var y = Math.floor(-oy / cas); y * cas + oy < h; y++) {
      for (var x = Math.floor(-ox / cas); x * cas + ox < w; x++) {
        if (e(x, y)) continue;
        var orlo = false;
        for (var i = -1; i <= 1 && !orlo; i++) for (var j = -1; j <= 1 && !orlo; j++) orlo = e(x + i * ORLO, y + j * ORLO);
        c.fillStyle = orlo ? motivo : tinta;
        c.fillRect(tx + x * cas, ty + y * cas, cas, cas);
      }
    }
    c.restore();
  }
  function ingrandisci(passo) {
    var i = SCALE.indexOf(scala) + passo;
    if (i < 0 || i >= SCALE.length) return;
    scala = SCALE[i];
    U6.scrivi('leggio.scala', scala);
    el('piu').disabled = i === SCALE.length - 1;
    el('meno').disabled = i === 0;
    disegnaCarta();
  }

  // --- in alto: dove siete, l'ora, il cielo -------------------------------------------------------------------------
  var firmaCielo = '';
  function disegnaTesta(r) {
    var st = r.stato, m;
    if (!st) {
      riscrivi('luogo', 'Britannia');
      riscrivi('ora', '');
      riscrivi('dove', 'Il gioco non ha ancora raccontato niente: avviatelo, e qui comparirà la compagnia.');
      el('astri').hidden = true;
      return;
    }
    riscrivi('luogo', esc(st.luogo));
    riscrivi('ora', esc((st.ora || '').replace(/^0(\d)/, '$1')));
    // il nome del luogo sta gia' sopra: qui la data, la strada quando siete in viaggio, il livello sotto terra
    var pezzi = [st.data ? U6.dataGioco(st.data) : ''];
    if (st.luogo === 'In viaggio' && st.dove) pezzi.push(st.dove);
    if (st.z > 0 && st.livello !== st.luogo) pezzi.push(st.livello);
    if (st.fascia) pezzi.push('Karma: ' + st.fascia);
    riscrivi('dove', esc(pezzi.filter(Boolean).join(' · ')));
    m = /^(\d+)-(\d+)-(\d+)$/.exec(st.data || '');
    var ora = parseInt(st.ora, 10), lune = U6.Lune && U6.Lune.stato(st.data, st.ora, null), firma = [st.data, ora, st.z, st.eclissi].join('|');
    if (!m || isNaN(ora)) { el('astri').hidden = true; firmaCielo = ''; return; }
    if (firma === firmaCielo) return;
    firmaCielo = firma;
    U6.cielo.disegna(el('volta'), +m[2], ora, st.z, st.eclissi).then(function () { el('astri').hidden = false; }, function () { firmaCielo = ''; });
    riscrivi('lune', !lune ? '' : [lune.trammel, lune.felucca].map(function (l) {
      return U6.tesseraHtml(l.tessera, 1, l.nome + ': ' + l.nomeFase);
    }).join(''));
  }

  // --- la compagnia -------------------------------------------------------------------------------------------------
  // un pezzo di foglio come immagine: la prima tessera della figura (quella della casella dell'attore)
  function figuraHtml(f) {
    var p = (f || []).filter(function (q) { return !q[3] && !q[4]; })[0];
    return p ? '<span class="figura" data-foglio="' + p[0] + '" style="--x:' + p[1] + ';--y:' + p[2] + '" aria-hidden="true"></span>' : '';
  }
  function disegnaCompagnia(r) {
    riscrivi('compagnia', r.compagnia.map(function (c) {
      var pieno = c.pfmax ? Math.max(0, Math.min(100, Math.round(100 * c.pf / c.pfmax))) : 100;
      var detto = c.nome + ', ' + plurale(c.pf, 'un punto vita', 'punti vita') + (c.pfmax ? ' su ' + c.pfmax : '') + (c.veleno ? ', col veleno in corpo' : '') +
        (c.critica ? ', in pericolo' : '') + (c.liv ? ', livello ' + c.liv : '');
      return '<li' + (c.veleno ? ' data-salute="veleno"' : c.critica ? ' data-salute="critica"' : '') + ' aria-label="' + esc(detto) + '">' + figuraHtml(c.figura) +
        '<span class="nome' + (c.nome.length > 7 ? ' lungo' : '') + '">' + esc(c.nome) + '</span><span class="barra-fiamma piccola"><span style="width:' + pieno + '%"></span></span>' +
        '<span class="pf">' + c.pf + '</span></li>';
    }).join(''));
    el('compagnia').parentNode.hidden = !r.compagnia.length;
  }

  // --- i pannelli ---------------------------------------------------------------------------------------------------
  function ritratto(n, nome) {
    return n === null ? '<span class="senza-ritratto" aria-hidden="true">' + U6.tesseraHtml(385, 2) + '</span>' :
      '<img src="assets/u6/ritratti/' + String(n).padStart(3, '0') + '.png" width="56" height="64" alt="' + esc('Ritratto di ' + nome) + '">';
  }
  function paroleHtml(parole) {
    return '<ul class="parole">' + parole.map(function (p) { return '<li>' + esc(p) + '</li>'; }).join('') + '</ul>';
  }
  function distanza(v) { return v.passi <= 1 || !v.dir ? 'proprio qui' : v.passi + ' passi a ' + v.dir; }

  function disegnaFare(r) {
    riscrivi('corpo-fare', !r.fare.length ? '<p class="vuoto">Nessuna missione aperta.</p>' : '<ol class="missioni">' + r.fare.map(function (m) {
      return '<li' + (m.qui ? ' class="qui"' : '') + '><h3>' + esc(m.titolo) + '</h3>' +
        (m.qui ? '<p class="qui-vicino">' + U6.tesseraHtml(404) + '<span>' + esc(m.qui) + '</span></p>' : '') +
        '<p class="passo">' + esc(m.testo) + '</p>' + m.indizi.map(function (t) { return '<p class="indizio">' + esc(t) + '</p>'; }).join('') +
        '<p class="conto-missione">' + (m.conto === 'da cominciare' ? 'Da cominciare' : 'Passi compiuti: ' + esc(m.conto)) + '</p></li>';
    }).join('') + '</ol>');
  }
  function disegnaVicini(r) {
    var v = r.vicini, h = '';
    if (!r.stato) h = '<p class="vuoto">Non si sa ancora dov\'è la compagnia.</p>';
    else {
      h = v.noti.length ? '<ul class="persone">' + v.noti.map(function (p) {
        return '<li>' + ritratto(p.ritratto, p.nome) + '<div><h3>' + esc(p.nome) + '</h3><p>' + esc([p.lavoro, distanza(p)].filter(Boolean).join(' · ')) + '</p>' +
          (p.parole.length ? '<p class="da-chiedere">Da chiedere:</p>' + paroleHtml(p.parole.slice(0, 6)) : '') + '</div></li>';
      }).join('') + '</ul>' : '<p>' + (r.spoiler < 2 ? 'Nessuno di vostra conoscenza, qui intorno.' : 'Nessuno, qui intorno.') + '</p>';
      if (v.ignoti) h += '<p class="nota-grigia">' + (v.noti.length ? 'E ' : 'Ma ') +
        plurale(v.ignoti, 'una persona che non avete ancora incontrato', 'persone che non avete ancora incontrato') + '.</p>';
      h += '<p class="nota-grigia">Secondo le agende, a quest\'ora.</p>';
    }
    riscrivi('corpo-vicini', h);
    conto('vicini', v.noti.length);
  }
  function disegnaParole(r) {
    var p = r.parlando, h;
    if (p) {
      h = '<div class="persone parlando" data-quante="' + (p.parole.length < 3 ? 'poche' : p.parole.length < 6 ? 'alcune' : 'tante') + '"><div class="persona">' + ritratto(p.ritratto, p.nome) + '<div><p class="nota-grigia">State parlando con</p><h3>' + esc(p.nome) + '</h3></div></div>' +
        (p.parole.length ? '<p class="da-chiedere">' + (p.parole.length === 1 ? 'Mai chiesta' : 'Mai chieste') + ':</p>' + paroleHtml(p.parole) :
          '<p>Dalle conversazioni di prima non restano parole da chiedere.</p>') +
        '<p class="nota-grigia">Le parole nuove di questa conversazione arrivano quando la chiudete.</p></div>';
    } else {
      var altri = r.vicini.noti.filter(function (v) { return v.parole.length; });
      h = '<p>Quando parlate con qualcuno, qui compaiono le parole che ha nominato e che non gli avete mai chiesto.</p>' +
        (altri.length ? '<h3>Qui intorno</h3><ul class="persone">' + altri.map(function (v) {
          return '<li>' + ritratto(v.ritratto, v.nome) + '<div><h3>' + esc(v.nome) + '</h3>' + paroleHtml(v.parole) + '</div></li>';
        }).join('') + '</ul>' : '');
    }
    riscrivi('corpo-parole', h);
    conto('parole', p ? p.parole.length : 0);
  }
  function disegnaNovita(r) {
    riscrivi('corpo-novita', !r.novita.length ? '<p class="vuoto">Ancora nessun traguardo e nessun passo compiuto.</p>' : '<ul class="novita">' + r.novita.map(function (n) {
      var q = String(n.gioco || '').split(' ');
      return '<li>' + U6.tesseraHtml(n.tipo === 'traguardo' ? T_TRAGUARDO : T_PASSO) + '<div><p>' + esc(n.testo) + '</p>' +
        (q[0] ? '<p class="nota-grigia">' + esc(U6.dataGioco(q[0], q[1])) + '</p>' : '') + '</div></li>';
    }).join('') + '</ul>');
  }
  function conto(k, n) {
    var c = document.querySelector('[data-vai="' + k + '"] .conto'), t = n > 0 ? String(Math.min(n, 99)) : '';
    if (c.textContent !== t) c.textContent = t;
    c.hidden = !t;
  }

  // la barra in basso porta ai pannelli, che si scorrono anche col pollice
  var pannelli = el('pannelli'), attuale = 'fare', prima = null, toccato = 0;
  function vai(k, subito) {
    var p = el('pannello-' + k), calmo = subito || (window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches);
    pannelli.scrollTo({ left: p.offsetLeft - pannelli.offsetLeft, behavior: calmo ? 'instant' : 'smooth' });
    segna(k);
  }
  function segna(k) {
    attuale = k;
    document.querySelectorAll('#voci [data-vai]').forEach(function (b) {
      var qui = b.getAttribute('data-vai') === k;
      if (qui) { b.setAttribute('data-scelto', ''); b.setAttribute('aria-current', 'true'); } else { b.removeAttribute('data-scelto'); b.removeAttribute('aria-current'); }
    });
    if (k === 'novita' && ultima && ultima.novita.length) { letteNovita = ultima.novita[0].id; conto('novita', 0); }
  }
  function pannelloVisto() {
    var i = Math.round(pannelli.scrollLeft / Math.max(1, pannelli.clientWidth));
    var p = pannelli.children[Math.max(0, Math.min(pannelli.children.length - 1, i))];
    return p.getAttribute('data-pannello');
  }

  // una conversazione porta davanti le parole; quando finisce si torna dov'eravate, se nel frattempo non avete toccato
  function segui(r) {
    var parla = !!r.parlando;
    if (parla && prima === null) {
      prima = attuale;
      if (attuale !== 'parole' && Date.now() - toccato > 8000) vai('parole');
    } else if (!parla && prima !== null) {
      if (attuale === 'parole' && prima !== 'parole' && Date.now() - toccato > 8000) vai(prima);
      prima = null;
    }
  }

  // --- gli annunci: un traguardo o un passo nuovo ---------------------------------------------------------------------
  var coda = [], timerAnnuncio = 0;
  function annuncia(r) {
    var cima = r.novita.length ? r.novita[0].id : 0;
    if (vistaNovita === null) { vistaNovita = letteNovita = cima; return; }      // cio' che c'era gia' non e' una novita'
    var nuove = r.novita.filter(function (n) { return n.id > vistaNovita; }).reverse();
    vistaNovita = cima;                                                         // anche se scende: un'altra partita
    if (letteNovita > cima) letteNovita = cima;
    coda = coda.concat(nuove);
    if (nuove.length && !timerAnnuncio) prossimoAnnuncio();
    conto('novita', attuale === 'novita' ? 0 : r.novita.filter(function (n) { return n.id > letteNovita; }).length);
  }
  function prossimoAnnuncio() {
    var n = coda.shift(), a = el('annuncio');
    clearTimeout(timerAnnuncio);
    timerAnnuncio = 0;
    a.hidden = !n;
    if (!n) return;
    a.innerHTML = '<span class="cartiglio">' + U6.tesseraHtml(n.tipo === 'traguardo' ? T_TRAGUARDO : T_PASSO, 2) + '<span>' + esc(n.testo) + '</span></span>';
    U6.cornici(a);
    el('detto').textContent = n.testo;
    timerAnnuncio = setTimeout(prossimoAnnuncio, ANNUNCIO);
  }

  // --- il giro ----------------------------------------------------------------------------------------------------------
  function avviso(testo, link) {
    var f = el('fermo');
    f.hidden = !testo;
    var h = esc(testo || '') + (link ? ' <a href="./">Inserite la chiave</a>' : '');
    if (f.innerHTML !== h) f.innerHTML = h;
  }
  function mostra(r) {
    var cambia = !ultima || JSON.stringify([ultima.stato, ultima.carta, ultima.attivo]) !== JSON.stringify([r.stato, r.carta, r.attivo]);
    ultima = r;
    document.body.setAttribute('data-stato', r.attivo ? 'vivo' : r.stato ? 'fermo' : 'vuoto');
    disegnaTesta(r);
    disegnaCompagnia(r);
    if (cambia) disegnaCarta();                       // dopo la compagnia, che puo' cambiare il posto della carta
    disegnaFare(r); disegnaVicini(r); disegnaParole(r); disegnaNovita(r);
    segui(r);
    annuncia(r);
    riscrivi('nota-spoiler', 'Spoiler: <strong>' + ['Nessuno', 'Prudente', 'Tutto'][r.spoiler] + '</strong>. Si cambia dalle Preferenze, sul computer.');
    avviso(r.attivo || !r.stato ? '' : 'Il gioco è chiuso: qui resta l\'ultimo stato.');
  }
  function chiedi() {
    clearTimeout(timer);
    var ferma = window.AbortController ? new AbortController() : null;
    var scade = setTimeout(function () { if (ferma) ferma.abort(); }, ATTESA);
    fetch('api.php?azione=leggio', { credentials: 'same-origin', cache: 'no-store', signal: ferma ? ferma.signal : undefined }).then(function (x) {
      if (x.status === 403) { var e = new Error('chiave'); e.chiave = true; throw e; }
      if (!x.ok) throw new Error('stato ' + x.status);
      return x.json();
    }).then(function (r) { falliti = 0; mostra(r); }).catch(function (e) {
      falliti++;
      if (e && e.chiave) avviso('La chiave non vale più: inquadrate il codice nuovo nel terminale.', true);
      else if (falliti > 1) avviso('Il computer non risponde: riprovo.');
    }).then(function () {
      clearTimeout(scade);
      if (!document.hidden) timer = setTimeout(chiedi, falliti ? Math.min(SPENTO, ACCESO * falliti) : ultima && ultima.attivo ? ACCESO : SPENTO);
    });
  }

  // --- lo schermo acceso ------------------------------------------------------------------------------------------------
  var veglia = { voluta: U6.leggi('leggio.veglia', true) !== false, blocco: null, video: null, come: '' };
  function diVeglia() {
    var b = el('veglia'), t = !veglia.voluta ? 'Lo schermo si spegne quando vuole il telefono.' :
      veglia.come === 'sistema' ? 'Lo schermo resta acceso finché questa pagina è davanti.' :
      veglia.come === 'filmato' ? 'Lo schermo dovrebbe restare acceso finché questa pagina è davanti. Se si spegne lo stesso, allungate lo spegnimento nelle impostazioni del telefono.' :
      veglia.come === 'no' ? 'Questo browser non lo permette: allungate lo spegnimento dello schermo nelle impostazioni del telefono.' : 'Toccate lo schermo una volta per tenerlo acceso.';
    b.setAttribute('aria-pressed', String(veglia.voluta));
    b.toggleAttribute('data-scelto', veglia.voluta);
    if (el('veglia-stato').textContent !== t) el('veglia-stato').textContent = t;
  }
  function filmato() {
    if (veglia.video) return veglia.video.play();
    var c = document.createElement('canvas'), x = c.getContext('2d'), v = document.createElement('video');
    if (!c.captureStream || !('srcObject' in v) || /iPhone|iPad|iPod/.test(navigator.userAgent)) return Promise.reject(new Error('no'));
    c.width = c.height = 2;
    v.muted = true;
    v.setAttribute('playsinline', '');
    v.setAttribute('aria-hidden', 'true');
    v.className = 'filmato-veglia';
    v.srcObject = c.captureStream(1);
    // un fotogramma ogni tanto: senza, il filmato non ha immagini e per il browser non e' un filmato
    var n = 0, batti = function () { x.fillStyle = ++n % 2 ? CONTORNO : ORO; x.fillRect(0, 0, 2, 2); };
    batti();
    veglia.batti = setInterval(batti, 2000);
    document.body.appendChild(v);
    veglia.video = v;
    return v.play();
  }
  function tieniAcceso() {
    if (!veglia.voluta || document.hidden || veglia.blocco) return;
    var ripiego = function () {
      filmato().then(function () { veglia.come = 'filmato'; }, function (e) { veglia.come = e && e.name === 'NotAllowedError' ? '' : 'no'; }).then(diVeglia);
    };
    if (!navigator.wakeLock || !window.isSecureContext) { ripiego(); return; }
    veglia.blocco = 'chiesto';
    navigator.wakeLock.request('screen').then(function (w) {
      veglia.blocco = w;
      veglia.come = 'sistema';
      w.addEventListener('release', function () { veglia.blocco = null; });
      if (!veglia.voluta) lasciaSpegnere(); else diVeglia();
    }, function () { veglia.blocco = null; ripiego(); });
  }
  function lasciaSpegnere() {
    if (veglia.blocco && veglia.blocco.release) veglia.blocco.release();
    if (veglia.video) { veglia.video.pause(); veglia.video.srcObject = null; veglia.video.remove(); veglia.video = null; clearInterval(veglia.batti); }
    veglia.come = '';
    diVeglia();
  }

  // Il pixel di gioco qui e' sempre quello automatico di comune.js (il numero intero di pixel dello schermo piu' vicino a
  // 2 px CSS): con la scala 3x, che altrove si puo' scegliere, su un telefono i pannelli sparirebbero. Poi, quanti ce ne
  // stanno: sotto le soglie la pagina si stringe (leggio.css); in orizzontale ogni meta' conta la sua
  function misura() {
    var d = window.devicePixelRatio || 1, px = Math.max(1, Math.round(2 * d)) / d;
    var w = window.innerWidth, h = window.innerHeight, coricato = w >= h;
    document.documentElement.style.setProperty('--px', px + 'px');
    document.documentElement.style.setProperty('--s-mezza', String(Math.max(1, Math.round(d)) / (px * d)));
    document.body.toggleAttribute('data-stretto', (coricato ? w / 2 : w) / px < 240);
    document.body.toggleAttribute('data-basso', coricato && h / px < 240);
  }

  // --- i comandi della pagina ---------------------------------------------------------------------------------------------
  function diPreferenze() {
    var grande = U6.leggi('leggio.grande', false) === true, lume = U6.preferenze().tema === 'candela';
    document.body.toggleAttribute('data-grande', grande);
    el('lume').setAttribute('aria-pressed', String(lume)); el('lume').toggleAttribute('data-scelto', lume);
    el('grande').setAttribute('aria-pressed', String(grande)); el('grande').toggleAttribute('data-scelto', grande);
  }
  el('piu').addEventListener('click', function () { ingrandisci(1); });
  el('meno').addEventListener('click', function () { ingrandisci(-1); });
  el('voci').addEventListener('click', function (e) { var b = e.target.closest('[data-vai]'); if (b) vai(b.getAttribute('data-vai')); });
  el('annuncio').addEventListener('click', function () { coda = []; prossimoAnnuncio(); vai('novita'); });
  el('veglia').addEventListener('click', function () {
    veglia.voluta = !veglia.voluta;
    U6.scrivi('leggio.veglia', veglia.voluta);
    if (veglia.voluta) { tieniAcceso(); diVeglia(); } else lasciaSpegnere();
  });
  el('lume').addEventListener('click', function () { U6.impostaPreferenze({ tema: U6.preferenze().tema === 'candela' ? 'pergamena' : 'candela' }); });
  el('grande').addEventListener('click', function () { U6.scrivi('leggio.grande', U6.leggi('leggio.grande', false) !== true); diPreferenze(); });
  if (document.documentElement.requestFullscreen && document.fullscreenEnabled) {
    el('intero').hidden = false;
    el('intero').addEventListener('click', function () {
      if (document.fullscreenElement) document.exitFullscreen(); else document.documentElement.requestFullscreen().catch(function () { /* negato */ });
    });
    document.addEventListener('fullscreenchange', function () {
      var si = !!document.fullscreenElement;
      el('intero').setAttribute('aria-pressed', String(si)); el('intero').toggleAttribute('data-scelto', si);
    });
  }
  document.addEventListener('u6:preferenze', function () { misura(); diPreferenze(); vai(attuale, true); chiediDisegno(); });
  // il primo tocco avvia cio' che il browser concede solo a un gesto; e chi tocca comanda: la pagina non cambia pannello da se'
  document.addEventListener('pointerdown', function () { toccato = Date.now(); }, { passive: true });
  document.addEventListener('click', function (e) { if (veglia.voluta && !veglia.come && !e.target.closest('#veglia')) tieniAcceso(); });
  var fermoScorrere = 0;
  pannelli.addEventListener('scroll', function () {
    clearTimeout(fermoScorrere);
    fermoScorrere = setTimeout(function () { var k = pannelloVisto(); if (k !== attuale) segna(k); }, 120);
  }, { passive: true });
  document.addEventListener('visibilitychange', function () {
    if (document.hidden) { clearTimeout(timer); return; }
    chiedi();
    tieniAcceso();
  });
  if (window.ResizeObserver) new ResizeObserver(chiediDisegno).observe(el('carta').parentNode);
  window.addEventListener('resize', function () { misura(); chiediDisegno(); vai(attuale, true); });

  misura();
  ingrandisci(0);
  diPreferenze();
  segna('fare');
  diVeglia();
  chiedi();
  tieniAcceso();
}());
