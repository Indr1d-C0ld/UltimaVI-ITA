/* Mappa di Britannia: mappa navigabile di Ultima VI in italiano, con note, disegni e la posizione del giocatore in
   tempo reale. Coordinate: caselle di gioco; allo zoom 6 una casella e' 16 px.
   F5.4 (PROGETTO_F5.md 5.5, «Mappa: lo schermo di gioco», con le decisioni del 30 settembre 2026): la colonna delle
   viste a destra (index.php, mappa.css) con il cielo (cielo.js), la compagnia come la vista del gioco (party_view.cpp:
   al piu' cinque righe, con le frecce), la barra del karma, i comandi della mappa, la tavolozza del disegno e il rotolo
   con le ultime righe della cronaca (17 colonne, righe intere) e il prompt che e' anche la ricerca. Sulla carta le
   tessere del gioco, dal foglio degli sprite (dati/sprite.json e assets/u6/sprite.png, contratto F5.4) o dal foglio
   ridotto icone.png: i personaggi a pallino fino allo zoom 4 e col loro sprite dal 5, gli oggetti con la loro tessera
   agli zoom 4 e 5 e con la cornice del colore della categoria da vicino, tutti disegnati su canvas (niente centinaia di
   segnaposto nel DOM); l'Avatar dal vivo con la sua tessera o quella del veicolo, sopra le etichette dei luoghi. Le
   coordinate come il sestante (con W per l'ovest), e quelle da scrivere nella sfera di cristallo. Sotto circa 1024 px
   la colonna e' un cassetto in basso. Usa i moduli delle proposte della F5.4 se ci sono: U6.Lune, U6.Sfera,
   U6.Sestante, U6.Esplorata, U6.Provviste.
   F6.6 (PROGETTO_F6.md §3.8, D35 a): lo strato «Botteghe» del rotolo «Mostra», spento di serie: le insegne aperte o
   chiuse all'ora della carta (U6.Botteghe di comune.js, «le botteghe» qui sotto). */
(function () {
  'use strict';

  var LIVELLI = ['Superficie', 'Sotterranei, livello 1', 'Sotterranei, livello 2',
    'Sotterranei, livello 3', 'Sotterranei, livello 4', 'Terra dei Gargoyle'];
  // i colori delle categorie di oggetti, dalla tavolozza del gioco (l'indice accanto): da vicino la cornice
  // dell'oggetto sulla carta e, nella legenda, la cornice della sua tessera; le note e i disegni hanno i sei colori
  // comuni di U6.COLORI_NOTE (comune.js)
  var COLORI_CAT = {
    luoghi: '#ffcb14', personaggi: '#ffffff', trama: '#ffff55', leggibili: '#fff7c3', tesori: '#ffdf38',   // 36 0f 0e 31 34
    armi: '#d3613c', magia: '#ff55ff', luoghi_ogg: '#4196ff', cibo: '#75b600', uova: '#8e0000',             // 42 0d 75 5a 2b
    altro: '#aa754d', note: window.U6.COLORI_NOTE.oro, disegni: window.U6.COLORI_NOTE.rosso                 // ab
  };
  var COLORE_CREATURA = '#d3966d';   // a9: il pallino dei personaggi senza nome (0f quello dei personaggi col nome)
  // le tessere della legenda (5.5: «la legenda usa le tessere»), ognuna con le alternative se il foglio non la ha: uno
  // sprite, la Sfera delle Lune, un libro, un forziere, una spada, un bastone, una scala, una pagnotta, un uovo, un
  // barile. I luoghi hanno il pallino, come sulla carta
  var TESSERE_CAT = {
    personaggi: [1721, 1545, 1785], trama: [607, 603], leggibili: [690], tesori: [619], armi: [554], magia: [936, 596],
    luoghi_ogg: [630], cibo: [656], uova: [1256, 364], altro: [752, 623]
  };
  var ACCESI_DI_SERIE = { luoghi: true, personaggi: true, botteghe: false, trama: true, leggibili: true, tesori: false,
    armi: false, magia: false, luoghi_ogg: true, cibo: false, uova: false, altro: false, note: true, disegni: true,
    calore: false, via: true, esplorata: false, traguardi: true, notte: true, porte: true };
  // calore, via, esplorata e traguardi sono gli strati dalla cronaca (F5.2, F5.4, onda 2); notte il velo della notte.
  // Onda 4: porte, le porte d'ingresso, i nomi delle botteghe e delle stanze da vicino (assets/strade.js).
  // Onda 2: la via dell'ultima sessione e i traguardi appuntati sono accesi di serie, e cosi' il velo della notte
  var ZOOM_INSEGNE = 4;   // le botteghe (F6.6): fino allo zoom 3 un pallino, da qui l'insegna
  var CONTORNO = '#000000';   // 00, il contorno della via e degli sprite
  var ORO = '#ffcb14';        // 36, l'anello dell'Avatar dal vivo
  var ZOOM_OGGETTI = 4, ZOOM_SPRITE = 5, ZOOM_CORNICI = 6;
  var TESSERA_CURSORE = 365;   // il bersaglio di «Guarda» sulla mappa di gioco
  var TESSERA_AVATAR = 1785;
  // le tessere doppie dei veicoli (TILEFLAG: la nave larga, la mongolfiera larga e alta), se sprite.json non dice quali
  // sono doppie (larghe, alte); il motore le compone con t-1 a ovest, poi a nord, poi a nord-ovest (map_window.cpp,
  // drawTile)
  var DOPPIE_DI_SERIE = { 1845: [2, 1], 1887: [2, 2] };
  var LAVORI = {  // tipi di lavoro delle agende (u6_actor.cpp, get_worktype_string)
    0: 'è immobile', 12: 'pascola', 14: 'è immobile', 15: 'fa la guardia', 16: 'fa la guardia', 17: 'sta di vedetta',
    0x86: 'è in cammino', 0x87: 'sta in piedi', 0x88: 'sta in piedi', 0x89: 'sta in piedi', 0x8a: 'sta in piedi',
    0x8b: 'fa la ronda', 0x8c: 'fa la ronda', 0x8d: 'va avanti e indietro', 0x8e: 'va avanti e indietro',
    0x8f: 'gironzola', 0x90: 'lavora', 0x91: 'dorme', 0x92: 'siede', 0x93: 'mangia', 0x94: 'lavora nei campi',
    0x95: 'suona', 0x96: 'chiacchiera', 0x98: 'suona la campana', 0x99: 'attacca briga', 0x9a: 'dà la caccia ai topi',
    0x9b: 'attacca la compagnia'
  };
  // karma 0-99, a fasce di 20 come la barra del gioco (karma_bar.cpp; nomi da scummvm_extra.po)
  var FASCE = ["Via dell'ombra", 'Cammino incerto', 'Viandante onesto', 'Sentiero della Virtù', 'Esemplare di Virtù'];
  var RIGHE_COMPAGNIA = 5;   // party_view.cpp: «can only display/handle 5 at a time»
  var RIGHE = 30;            // le righe della cronaca nel rotolo

  // --- utilita' (assets/comune.js) -----------------------------------------------------
  var U6 = window.U6, el = U6.el, esc = U6.esc, maiuscola = U6.maiuscola, normalizza = U6.normalizza,
    leggi = U6.leggi, scrivi = U6.scrivi, api = U6.api;
  function ll(x, y) { return L.latLng(y + 0.5, x + 0.5); }
  function densita() { return window.devicePixelRatio || 1; }
  function modulo(nome, funzione) { return !!(U6[nome] && typeof U6[nome][funzione] === 'function'); }
  // il cassetto: la colonna diventa un cassetto in basso sotto circa 1024 px e sui tablet in verticale (decisione 2;
  // la stessa condizione di mappa.css, §8); il telefono (base.css) ha in piu' la barra delle sezioni in basso
  var cassetto = window.matchMedia('(max-width: 1024px), (orientation: portrait) and (max-width: 1200px)');
  var telefono = window.matchMedia('(max-width: 700px)');
  function nelCassetto() { return cassetto.matches; }

  // --- le tessere: il foglio degli sprite e il foglio ridotto ----------------------------------------------------
  // dati/sprite.json (contratto F5.4, strumenti/genera_dati.py): tessera[obj] la tessera di un oggetto (per i tipi
  // d'attore quella rivolta in basso, come U6Actor::get_downward_facing_tile_num), foglio[tessera] = [colonna, riga] in
  // sprite.png (lato 16), pezzi[obj] la figura intera degli attori di piu' tessere ([tessera, dx, dy] nell'ordine in cui
  // disegnarle, (0, 0) la casella dell'attore: la nave, la mongolfiera, i draghi, il cavallo), larghe e alte le tessere
  // doppie, png[n] la tessera di un PNG che nella partita nuova e' un oggetto (chi dorme, Sinjen alla gogna). Se sprite.json non dice quali sono doppie valgono quelle dei veicoli (DOPPIE_DI_SERIE). Una tessera che
  // sprite.png non ha (da_icone) si prende da icone.png (U6.icone())
  var SPRITE = { tessera: {}, foglio: {}, lato: 16, doppie: {}, pezzi: {}, png: {} };
  function caricaImmagine(src) {
    return new Promise(function (ok) {
      var i = new Image();
      i.onload = function () { ok(i); };
      i.onerror = function () { ok(null); };
      i.src = src;
    });
  }
  var fogli = { sprite: null, icone: null };
  var fogliPronti = Promise.all([caricaImmagine(U6.immagine('sprite')), caricaImmagine(U6.immagine('icone'))]).then(function (r) {
    fogli.sprite = r[0]; fogli.icone = r[1];
  });
  // dove sta la tessera t: { img, x, y } (pixel a 1x), o null
  function fonte(t) {
    var f = SPRITE.foglio[t];
    if (f && fogli.sprite) return { img: fogli.sprite, x: f[0] * SPRITE.lato, y: f[1] * SPRITE.lato };
    var i = U6.icone()[t];
    if (i && fogli.icone) return { img: fogli.icone, x: i[0], y: i[1] };
    return null;
  }
  function haTessera(t) { return !!(SPRITE.foglio[t] || U6.icone()[t]); }
  function tesseraDi(obj) { return obj != null && SPRITE.tessera[obj] != null ? +SPRITE.tessera[obj] : null; }

  // Le figure: una o piu' tessere composte come il motore. { chiave, parti: [[tessera, dx, dy], ...], x0, y0, w, h }:
  // le tessere nell'ordine in cui si disegnano, (0, 0) la casella dell'oggetto; x0 e y0 lo scarto (0 o meno)
  // dell'angolo in alto a sinistra, w e h la misura in caselle. Una tessera doppia si compone solo se il foglio ha
  // anche le tessere che la completano
  var figure = {};
  function componi(chiave, parti) {
    var x0 = 0, y0 = 0, x1 = 0, y1 = 0;
    parti.forEach(function (p) { x0 = Math.min(x0, p[1]); y0 = Math.min(y0, p[2]); x1 = Math.max(x1, p[1]); y1 = Math.max(y1, p[2]); });
    return { chiave: chiave, parti: parti, x0: x0, y0: y0, w: x1 - x0 + 1, h: y1 - y0 + 1 };
  }
  function figuraTessera(t) {
    var k = 't' + t;
    if (figure[k]) return figure[k];
    var d = SPRITE.doppie[t], larga = !!d && d[0] === 2, alta = !!d && d[1] === 2, n = t, parti = [];
    if (larga && alta) parti.push([t - 3, -1, -1]);
    if (alta) parti.push([t - (larga ? 2 : 1), 0, -1]);
    if (larga) parti.push([t - 1, -1, 0]);
    parti.push([n, 0, 0]);
    if (!parti.every(function (p) { return haTessera(p[0]); })) parti = [[t, 0, 0]];
    return (figure[k] = componi(k, parti));
  }
  // la figura di un oggetto (o di un attore): i pezzi se li ha, se no la sua tessera (con le doppie); null senza
  function figuraOggetto(obj) {
    if (obj == null) return null;
    var k = 'o' + obj;
    if (figure[k] !== undefined) return figure[k];
    var pz = SPRITE.pezzi[obj], t = tesseraDi(obj), f = null;
    if (Array.isArray(pz) && pz.length) {
      var parti = pz.filter(function (p) { return Array.isArray(p) && haTessera(+p[0]); }).map(function (p) { return [+p[0], +p[1] || 0, +p[2] || 0]; });
      if (parti.length) f = componi(k, parti);
    }
    if (!f && t != null && haTessera(t)) f = figuraTessera(t);
    return (figure[k] = f);
  }
  // il canvas a 1x di una figura, con intorno un bordo di 'bordo' pixel: 0 niente, 1 il contorno 00, 2 l'anello d'oro 36
  // e fuori il contorno 00 (l'Avatar dal vivo). Il contorno e' fatto qui, a pixel della tessera (decisione 7, pixel
  // interi: nel prototipo era un drop-shadow CSS di 1 px, mezzo pixel di gioco)
  var tele = {};
  function tela(fig, bordo) {
    var b = bordo || 0, k = fig.chiave + ':' + b;
    if (tele[k]) return tele[k];
    var sprite = document.createElement('canvas'), ctx = sprite.getContext('2d');
    sprite.width = 16 * fig.w; sprite.height = 16 * fig.h;
    fig.parti.forEach(function (p) {
      var f = fonte(p[0]);
      if (f) ctx.drawImage(f.img, f.x, f.y, 16, 16, (p[1] - fig.x0) * 16, (p[2] - fig.y0) * 16, 16, 16);
    });
    var c = sprite;
    if (b) {
      c = document.createElement('canvas');
      c.width = sprite.width + 2 * b; c.height = sprite.height + 2 * b;
      var cc = c.getContext('2d');
      // la sagoma nel colore del bordo, spostata di 1 (e 2) pixel nelle quattro direzioni: un contorno a croce
      var sagoma = function (colore) {
        var s = document.createElement('canvas'), sc = s.getContext('2d');
        s.width = sprite.width; s.height = sprite.height;
        sc.drawImage(sprite, 0, 0);
        sc.globalCompositeOperation = 'source-in';
        sc.fillStyle = colore;
        sc.fillRect(0, 0, s.width, s.height);
        return s;
      };
      var passi = function (s, r) {
        for (var dy = -r; dy <= r; dy++) {
          for (var dx = -r; dx <= r; dx++) {
            if (Math.abs(dx) + Math.abs(dy) <= r && (dx || dy)) cc.drawImage(s, b + dx, b + dy);
          }
        }
      };
      passi(sagoma(CONTORNO), b);
      if (b === 2) passi(sagoma(ORO), 1);
      cc.drawImage(sprite, b, b);
    }
    return (tele[k] = c);
  }
  var urlTele = {};
  function urlTela(fig, bordo) {
    var k = fig.chiave + ':' + (bordo || 0);
    return urlTele[k] || (urlTele[k] = tela(fig, bordo).toDataURL('image/png'));
  }
  // Onda 3 (S1; sito.md difetto 11): la stessa figura in sei grigi della tavolozza (00 1b 19 17 14 0f, per luminosita'), per
  // il segno dell'Avatar a gioco spento: prima era un filter: grayscale con opacita', colori fuori tavolozza
  var GRIGI_FERMO = [[24, 0x00], [64, 0x45], [104, 0x65], [150, 0x86], [205, 0xba], [256, 0xff]];
  function urlTelaGrigia(fig, bordo) {
    var k = fig.chiave + ':' + (bordo || 0) + ':grigia';
    if (urlTele[k]) return urlTele[k];
    var da = tela(fig, bordo), c = document.createElement('canvas'), g = c.getContext('2d');
    c.width = da.width; c.height = da.height;
    g.drawImage(da, 0, 0);
    var d = g.getImageData(0, 0, c.width, c.height), p = d.data;
    for (var i = 0; i < p.length; i += 4) {
      if (!p[i + 3]) continue;
      var luce = 0.299 * p[i] + 0.587 * p[i + 1] + 0.114 * p[i + 2], j = 0;
      while (luce >= GRIGI_FERMO[j][0] && j < GRIGI_FERMO.length - 1) j++;
      p[i] = p[i + 1] = p[i + 2] = GRIGI_FERMO[j][1];
    }
    g.putImageData(d, 0, 0);
    return (urlTele[k] = c.toDataURL('image/png'));
  }
  // posa una figura su un canvas: (cx, cy) l'angolo in alto a sinistra della casella (0, 0), S pixel dello schermo per
  // pixel della tessera
  function posa(ctx, fig, bordo, cx, cy, S) {
    var img = tela(fig, bordo), b = bordo || 0;
    ctx.drawImage(img, cx + (fig.x0 * 16 - b) * S, cy + (fig.y0 * 16 - b) * S, img.width * S, img.height * S);
  }
  // una tessera in linea (legenda, risultati, compagnia): dal foglio ridotto con U6.tesseraHtml, se no dal foglio degli
  // sprite (.dal-foglio-sprite di mappa.css); scala 1 = 16 pixel di gioco, 0.5 la mezza tessera accanto al testo. I
  // numeri sono in ordine di preferenza: per ognuno si guardano tutti e due i fogli prima di passare al seguente (il
  // seguente e' un ripiego, come la tessera generica 623 o l'Avatar: revisione F5.4, difetto 6)
  function htmlTessera(numeri, scala, classi) {
    numeri = [].concat(numeri);
    for (var i = 0; i < numeri.length; i++) {
      var t = numeri[i], f = SPRITE.foglio[t];
      if (U6.icone()[t]) {
        var h = U6.tesseraHtml(t, scala);
        return classi ? h.replace('class="tessera', 'class="tessera ' + classi) : h;
      }
      if (f && fogli.sprite) {
        return '<span class="tessera dal-foglio-sprite' + (scala === 0.5 ? ' mezza' : '') + (classi ? ' ' + classi : '') + '" data-tessera="' + t +
          '" style="--x:' + f[0] * SPRITE.lato + ';--y:' + f[1] * SPRITE.lato + ';--largo-foglio:' + fogli.sprite.naturalWidth + '" aria-hidden="true"></span>';
      }
    }
    return U6.tesseraHtml(numeri[0], scala);
  }
  // una figura di piu' tessere (il gargoyle alato, il ciclope, i draghi) nella misura di una tessera: ridotta a pixel
  // interi (un pixel del foglio ogni due o tre, niente sfumature: i colori restano della tavolozza), centrata. Nei
  // risultati la tessera sola ne mostrerebbe un quarto
  var urlRidotte = {};
  function htmlFiguraRidotta(fig, scala) {
    var k = fig.chiave, url = urlRidotte[k];
    if (!url) {
      var q = Math.max(fig.w, fig.h), c = document.createElement('canvas'), ctx = c.getContext('2d'), sorgente = tela(fig, 0);
      var w = Math.round(16 * fig.w / q), h = Math.round(16 * fig.h / q);
      c.width = c.height = 16;
      ctx.imageSmoothingEnabled = false;
      ctx.drawImage(sorgente, 0, 0, sorgente.width, sorgente.height, Math.floor((16 - w) / 2), Math.floor((16 - h) / 2), w, h);
      url = urlRidotte[k] = c.toDataURL('image/png');
    }
    return '<span class="tessera figura-ridotta' + (scala === 0.5 ? ' mezza' : '') + '" style="background-image:url(' + url + ')" aria-hidden="true"></span>';
  }
  // la tessera di una figura (personaggio, oggetto): la figura ridotta se e' di piu' tessere, se no la sua tessera,
  // col ripiego dato
  function htmlFigura(fig, ripiego, scala) {
    if (fig && (fig.w > 1 || fig.h > 1)) return htmlFiguraRidotta(fig, scala);
    var t = fig ? fig.parti[fig.parti.length - 1][0] : null;
    return htmlTessera([t, ripiego].filter(function (n) { return n != null; }), scala);
  }

  // --- mappa -----------------------------------------------------------------------------
  L.Popup.prototype.options.minWidth = 220;
  L.Popup.prototype.options.maxWidth = 380;
  // i popup stanno nel rotolo (la cornice e' di base.css, il resto in mappa.css); i testi dei controlli in italiano
  L.Popup.prototype.options.className = 'rotolo';
  // etichette dei luoghi e suggerimenti a colori pieni: Leaflet li mette di serie a opacity 0,9, che li mescola con la
  // mappa e li porta fuori tavolozza
  L.Tooltip.prototype.options.opacity = 1;
  L.Control.Zoom.prototype.options.zoomInTitle = 'Ingrandisci';
  L.Control.Zoom.prototype.options.zoomOutTitle = 'Riduci';
  L.Control.Zoom.prototype.options.zoomOutText = '<span aria-hidden="true">-</span>';   // il meno del carattere del gioco
  var CRS = L.extend({}, L.CRS.Simple, { transformation: new L.Transformation(1 / 4, 0, 1 / 4, 0) });
  // meno movimento (prefers-reduced-motion): Leaflet anima in JavaScript scorrimenti, zoom, inerzia e comparsa delle
  // tessere, che la regola di base.css non ferma. Zoom animato e dissolvenza si scelgono all'apertura della pagina;
  // scorrimenti e zoom (Segui, ricerca, frecce, popup, pulsanti) e l'inerzia seguono la preferenza anche se cambia a
  // pagina aperta, perche' passano tutti da setView e panBy
  var menoMovimento = window.matchMedia('(prefers-reduced-motion: reduce)');
  var mappa = L.map('mappa', { crs: CRS, attributionControl: false, minZoom: 0, maxZoom: 8, zoomSnap: 1,
    zoomAnimation: !menoMovimento.matches, fadeAnimation: !menoMovimento.matches, markerZoomAnimation: !menoMovimento.matches,
    inertia: !menoMovimento.matches, renderer: L.canvas({ padding: 0.5 }) });
  (function () {
    var setView = mappa.setView, panBy = mappa.panBy;
    function fermo(opzioni) { return menoMovimento.matches && opzioni !== true ? L.extend({}, opzioni, { animate: false }) : opzioni; }
    mappa.setView = function (centro, zoom, opzioni) { return setView.call(this, centro, zoom, fermo(opzioni)); };
    mappa.panBy = function (spostamento, opzioni) { return panBy.call(this, spostamento, fermo(opzioni)); };
    if (menoMovimento.addEventListener) {
      menoMovimento.addEventListener('change', function () { mappa.options.inertia = !menoMovimento.matches; });
    }
  }());
  // i piani: coperture 290 (la carta senza gli oggetti raccolti, onda 4), notte 300, calore 350, oggetti 370, personaggi 380, mappa esplorata 385 (il velo, assets/esplorata.js), via 390,
  // disegni 400 (overlayPane), segnaposto 600 (luoghi col loro nome, note, segni della via; l'Avatar e i compagni dal
  // vivo hanno uno scarto che li mette sopra le scritte dei luoghi), suggerimenti 650
  mappa.createPane('coperture').style.zIndex = 290;
  mappa.getPane('coperture').style.pointerEvents = 'none';
  mappa.createPane('notte').style.zIndex = 300;   // il velo della notte (onda 2): sopra le tessere, sotto tutto il resto
  mappa.getPane('notte').style.pointerEvents = 'none';
  mappa.createPane('calore').style.zIndex = 350;
  mappa.createPane('oggetti').style.zIndex = 370;
  mappa.createPane('png').style.zIndex = 380;
  mappa.createPane('via').style.zIndex = 390;
  ['oggetti', 'png'].forEach(function (p) { mappa.getPane(p).classList.add('leaflet-piano-' + p); });

  var livello = 0, tessere = null;
  var dati = { luoghi: [], personaggi: [], oggetti: {}, libri: {}, categorie: [] };
  var perNumero = {}, luoghiEn = {};   // personaggi per numero d'attore (il campo n della compagnia, rif del diario), luoghi per nome inglese
  var stratoLuoghi = L.layerGroup();
  var accesi = L.extend({}, ACCESI_DI_SERIE, leggi('accesi', {}));
  // onda 2: prima la via era spenta di serie, e 'accesi' si salva intero a ogni interruttore (anche con via: false mai
  // scelto a mano). Chi aveva gia' degli strati salvati la trova accesa una volta: poi vale di nuovo la sua scelta
  if (!leggi('via.diserie', false)) {
    if (!accesi.via) { accesi.via = true; scrivi('accesi', accesi); }
    scrivi('via.diserie', true);
  }
  var note = [], stratoNote = L.layerGroup().addTo(mappa);

  function lato(lv) { return lv === 0 ? 1024 : 256; }
  function estensione(lv) { var n = lato(lv); return L.latLngBounds([0, 0], [n, n]); }
  // la casella e' sulla mappa del livello corrente, non nel bordo scuro concesso da setMaxBounds
  function sullaMappa(x, y) { var n = lato(livello); return x >= 0 && y >= 0 && x < n && y < n; }

  function impostaLivello(lv, vista) {
    livello = lv;
    el('livello').value = String(lv);
    if (tessere) mappa.removeLayer(tessere);
    var b = estensione(lv);
    tessere = L.tileLayer('tessere/' + lv + '/{z}/{x}/{y}.png', {
      minZoom: lv === 0 ? 0 : 2, maxZoom: 8, maxNativeZoom: 6, minNativeZoom: lv === 0 ? 0 : 2,
      bounds: b, noWrap: true, keepBuffer: 4
    }).addTo(mappa);
    mappa.setMinZoom(lv === 0 ? 1 : 3);
    mappa.setMaxBounds(b.pad(0.25));
    if (vista) mappa.setView(ll(vista.x, vista.y), vista.z);
    else mappa.fitBounds(b);
    nascondiSotto();
    costruisciLuoghi();
    rifaiBotteghe();
    rifaiPng();
    ridisegnaStrati(false, true);
    mostraStrati();
    disegnaNote();
    U6.Disegno.livello(lv);
    aggiornaVivo();
    caricaCalore();   // il calore si chiede livello per livello; la via e' gia' tutta qui, si ridisegna
    disegnaVia();
    velo('livello', lv);
    disegnaNotte();
    disegnaTraguardi();
    if (strade) strade.livello();
    if (stratoPorte) ridisegna(stratoPorte, false);
    cieloScelto();
    coprePresi();
    caricaOggetti(lv);
  }
  // gli oggetti di un livello (D17): una volta sola; arrivati, entrano nell'indice della ricerca e nel disegno
  var oggettiInArrivo = {};
  function caricaOggetti(lv) {
    if (dati.oggetti[lv]) return Promise.resolve(dati.oggetti[lv]);
    if (!oggettiInArrivo[lv]) {
      oggettiInArrivo[lv] = U6.dati('oggetti_' + lv).then(function (o) {
        dati.oggetti[lv] = Array.isArray(o) ? o : [];
        delete blocchiOggetti[lv];
        togliPresi(lv);
        coprePresi();
        indiceOggetti(lv);
        rifaiRicerca();
        if (+lv === livello) { ridisegnaStrati(false, true, true); nascondiSotto(); }
        return dati.oggetti[lv];
      }, function () { delete oggettiInArrivo[lv]; return []; });
    }
    return oggettiInArrivo[lv];
  }
  function caricaTuttiGliOggetti() { for (var i = 0; i < 6; i++) caricaOggetti(i); }
  // onda 4: cio' che la compagnia ha raccolto non sta piu' sulla carta (api.php?azione=oggetti_presi: le raccolte meno le
  // pose, [obj, x, y, z, quanti, dentro, fotogramma]). A ogni oggetto della carta si segna quanti ne mancano (o.via). Un oggetto
  // preso da terra che sulla carta non c'e' viene dal contenitore di quella casella: frugandolo, il gioco posa li' quel che
  // contiene. Dove stanno insieme oggetti dello stesso tipo ma diversi (le pozioni: il colore e' il fotogramma) la carta porta il
  // fotogramma (o.f): prima si toglie quello giusto, e uno qualunque solo se quello non c'e'
  var presi = { lista: [], firma: '[]', letti: 0 };
  function quantiDi(o) { return Math.max(0, (o.q || 1) - (o.via || 0)); }
  function togliPresi(lv) {
    var per = {};
    (dati.oggetti[lv] || []).forEach(function (o) {
      (function azzera(x) { delete x.via; (x.dentro || []).forEach(azzera); }(o));
      (per[o.x + ',' + o.y] = per[o.x + ',' + o.y] || []).push(o);
    });
    function togli(lista, obj, n, fr) {
      lista.forEach(function (o) {
        var k = o.o === obj && (fr === null || o.f === undefined || o.f === fr) ? Math.min(n, quantiDi(o)) : 0;
        if (k) { o.via = (o.via || 0) + k; n -= k; }
      });
      return n;
    }
    function neiContenitori(lista, obj, n, contenitore, fr) {
      lista.forEach(function (o) {
        if (!n || !o.dentro) return;
        if (!contenitore || o.o === contenitore) n = togli(o.dentro, obj, n, fr);
        n = neiContenitori(o.dentro, obj, n, contenitore, fr);
      });
      return n;
    }
    presi.lista.forEach(function (p) {
      var qui = +p[3] === +lv && per[p[1] + ',' + p[2]];
      if (!qui) return;
      var n = p[4];
      (p[6] === undefined ? [null] : [p[6], null]).forEach(function (fr) {
        n = p[5] ? neiContenitori(qui, p[0], n, p[5], fr) : neiContenitori(qui, p[0], togli(qui, p[0], n, fr), 0, fr);
      });
    });
  }
  // Le tessere della carta hanno gli oggetti dipinti al loro posto d'inizio partita: dove uno e' stato raccolto tutto (un
  // mucchio di cui resta qualcosa si vede ancora) si ridisegna la casella senza, da assets/u6/coperture.png. La casella senza
  // l'oggetto l'ha composta strumenti/genera_coperture.py dai file del gioco; quel che non torna coi file non c'e', e resta com'e'.
  // dati/coperture.json: per ogni livello [x, y, [posto in oggetti_N.json, ...], [toppa per ogni insieme di tolti, ...]]
  var coperture = null, stratoCoperture = null, firmaCoperte = '';
  function toppe(voci, oggetti) {
    var fuori = [];
    (voci || []).forEach(function (v) {
      var m = v[2].reduce(function (n, i, k) { return oggetti[i] && quantiDi(oggetti[i]) === 0 ? n | (1 << k) : n; }, 0);
      if (m) fuori.push({ x: v[0], y: v[1], t: v[3][m - 1] });
    });
    return fuori;
  }
  function coprePresi() {
    if (!presi.lista.length && !coperture) return;   // chi non ha raccolto niente non scarica nemmeno il foglio
    if (!coperture) {
      coperture = { attesa: Promise.all([U6.dati('coperture'), caricaImmagine(U6.immagine('coperture'))]).then(function (r) {
        if (!r[0] || !r[1]) { coperture = null; return; }
        coperture = { livelli: r[0].livelli, colonne: r[0].foglio[0], img: r[1] };
        coprePresi();
      }, function () { coperture = null; }) };
    }
    if (!coperture.livelli) return;
    var v = toppe(coperture.livelli[livello], dati.oggetti[livello] || []), firma = livello + JSON.stringify(v);
    if (firma === firmaCoperte) return;
    firmaCoperte = firma;
    coperture.blocchi = {};
    v.forEach(function (c) {
      var k = (c.x >> 4) + ',' + (c.y >> 4);
      (coperture.blocchi[k] = coperture.blocchi[k] || []).push(c);
    });
    if (stratoCoperture) mappa.removeLayer(stratoCoperture);
    stratoCoperture = !v.length ? null : new StratoCanvas({ pane: 'coperture', tileSize: 256, minZoom: 0, maxZoom: 8, noWrap: true,
      keepBuffer: 4, disegna: disegnaCoperture, className: 'strato-canvas' }).addTo(mappa);
  }
  function disegnaCoperture(canvas, coords) {
    var d = densita(), cella = Math.pow(2, coords.z) / 4, n = 256 / cella, x0 = coords.x * n, y0 = coords.y * n;
    var ctx = canvas.getContext('2d');
    ctx.imageSmoothingEnabled = cella * d < 16;   // da lontano si rimpicciolisce, come le tessere della carta
    ctx.imageSmoothingQuality = 'high';
    if (!coperture || !coperture.blocchi) return;
    nelRiquadro(coperture.blocchi, Math.floor(x0), Math.floor(y0), Math.ceil(x0 + n) - 1, Math.ceil(y0 + n) - 1).forEach(function (c) {
      var x = Math.round((c.x - x0) * cella * d), y = Math.round((c.y - y0) * cella * d);
      ctx.drawImage(coperture.img, c.t % coperture.colonne * 16, Math.floor(c.t / coperture.colonne) * 16, 16, 16, x, y,
        Math.round((c.x + 1 - x0) * cella * d) - x, Math.round((c.y + 1 - y0) * cella * d) - y);
    });
  }
  function leggiPresi() {
    if (Date.now() - presi.letti < 20000) return;
    presi.letti = Date.now();
    api('oggetti_presi').then(function (r) {
      var firma = JSON.stringify((r && r.presi) || []);
      if (!r || r.errore || firma === presi.firma) return;
      presi.firma = firma; presi.lista = r.presi;
      Object.keys(dati.oggetti).forEach(togliPresi);
      coprePresi();
      rifaiRicerca();
      ridisegnaStrati(false, true, true);
      nascondiSotto();
    }, function () { /* resta la carta di prima */ });
  }

  // --- contenuti -------------------------------------------------------------------------
  function testoLibro(t) {
    // <...> e' scritto nel font runico del gioco (maiuscole = rune, minuscole = gargoyle),
    // &...& e' la traduzione che lo segue
    return String(t).split(/(<[^>]*>|&[^&]*&)/).map(function (pezzo) {
      if (pezzo.charAt(0) === '<' && pezzo.slice(-1) === '>') {
        var dentro = pezzo.slice(1, -1);
        return '<span class="scritta" title="' + esc(dentro) + '" role="img" aria-label="' + esc(dentro) + '">' +
          dentro.split('').map(function (c) {
            var n = c.charCodeAt(0);
            if (c === ' ' || c === '\n') return c === ' ' ? '<span class="glifo-spazio"></span>' : '<br>';
            if (n > 127) return esc(c);
            return '<span class="glifo" style="background-position:-' + (n % 16) * 16 + 'px -' + Math.floor(n / 16) * 16 + 'px"></span>';
          }).join('') + '</span>';
      }
      if (pezzo.length > 1 && pezzo.charAt(0) === '&' && pezzo.slice(-1) === '&') {
        return '<span class="traduzione">' + esc(pezzo.slice(1, -1).trim()) + '</span>';
      }
      return esc(pezzo);
    }).join('');
  }

  function elencoOggetti(lista) {
    return '<ul>' + lista.filter(quantiDi).map(function (o) {
      return '<li>' + esc(maiuscola(o.n)) + (o.q ? ' ×' + quantiDi(o) : '') + (o.dentro ? elencoOggetti(o.dentro) : '') + '</li>';
    }).join('') + '</ul>';
  }

  // le coordinate come le da' il sestante (u6_usecode.cpp, use_sextant: solo in superficie e nella Terra dei Gargoyle,
  // a gradi di 8 caselle o di 2, centrate sul castello di Lord British), con W per l'ovest come la sfera di cristallo le
  // vuole (il sestante italiano scrive «O»: critica_meccaniche.md, proposta 7). Col modulo U6.Sestante (contratto F5.4,
  // assets/sestante.js) la stringa e' la sua; senza, lo stesso conto qui
  function sestante(x, y, z) {
    if (z !== 0 && z !== 5) return null;
    if (modulo('Sestante', 'testo')) {
      try {
        var s = U6.Sestante.testo(x, y, z);
        if (s) return String(s);
      } catch (e) { /* si ripiega sul conto qui sotto */ }
    }
    var d = z ? 2 : 8, gx = Math.floor(x / d), gy = Math.floor(y / d);
    return 'Lat. ' + (gy > 45 ? (gy - 45) + ' S' : (45 - gy) + ' N') + ', long. ' + (gx > 38 ? (gx - 38) + ' E' : (38 - gx) + ' W');
  }
  // le coordinate da scrivere nella sfera di cristallo (proposta 7): latitudine e longitudine, che la sfera chiede una
  // dopo l'altra, con N, S, E, W (parseLatLongString, u6_usecode.cpp:1430-1456). Col modulo valgono su ogni livello
  // (sotto terra la sfera divide per quattro, use_crystal_ball) e col grado piu' vicino al punto; senza, solo in
  // superficie e col grado del sestante
  function coordinateSfera(x, y, z) {
    if (modulo('Sestante', 'sfera')) {
      try {
        var s = U6.Sestante.sfera(x, y, z);
        if (s && typeof s === 'object') s = s.testo || [s.lat, s.lon].filter(Boolean).join(' ');
        if (s) return String(s);
        return null;
      } catch (e) { /* come sotto */ }
    }
    if (z !== 0) return null;
    var gx = Math.floor(x / 8), gy = Math.floor(y / 8);
    return (gy > 45 ? (gy - 45) + 'S' : (45 - gy) + 'N') + ' ' + (gx > 38 ? (gx - 38) + 'E' : (38 - gx) + 'W');
  }
  function doveTesto(x, y, z) {
    var s = sestante(x, y, z);
    return (s ? s + ' · ' : '') + x + ', ' + y;
  }
  // la riga del popup con la posizione: il sestante, le caselle e, in superficie, la sfera di cristallo da copiare
  function rigaPosizione(x, y, z) {
    var sf = coordinateSfera(x, y, z);
    return '<p class="posizione"><small>' + esc(doveTesto(x, y, z)) + '</small>' + (sf ? '<br><small>Nella sfera di cristallo: <span class="coord-sfera">' +
      esc(sf) + '</span></small> <button type="button" class="come-link copia-sfera" data-sfera="' + esc(sf) + '">copia</button>' : '') + '</p>';
  }

  function popupOggetto(o) {
    var h = '<h3>' + esc(maiuscola(o.n)) + (o.q ? ' ×' + quantiDi(o) : '') + '</h3>';
    if (o.libro !== undefined && dati.libri[o.libro]) h += '<div class="testo-libro">' + testoLibro(dati.libri[o.libro]) + '</div>';
    if (o.dentro) h += o.dentro.some(quantiDi) ? '<div>Contiene:</div>' + elencoOggetti(o.dentro) : '<div>È vuoto: avete già preso tutto.</div>';
    return h + rigaPosizione(o.x, o.y, livello);
  }

  // F6.0 (D40): il momento delle agende (U6.Agenda, comune.js) e' l'ora della carta, il giorno della settimana dello
  // stato (o quello chiesto dall'indirizzo con ?giorno=, dai Personaggi, finche' non si torna all'ora del gioco)
  var giornoScelto = null;
  function quandoCarta(ora) {
    return U6.Agenda.quando(stato, { ora: ora, settimana: seguoGioco() ? null : giornoScelto });
  }
  function oraAttivita(p, ora) {
    var q = quandoCarta(ora), pos = U6.Agenda.dove(p, q);
    return { x: pos.x, y: pos.y, z: pos.z, lavoro: pos.voce ? LAVORI[pos.voce[2]] || null : null, quando: q };
  }

  function popupPersonaggio(p, pos, ora) {
    var h = '<h3>' + esc(p.nome || maiuscola(p.tipo)) + '</h3>';
    if (p.aspetto) h += '<div>' + esc(maiuscola(p.aspetto)) + '</div>';
    if (p.agenda && p.agenda.length) {
      // chi ha voci legate a un giorno: il giorno della settimana e la regola; Dr Cat con Taynith «secondo l'agenda»
      var q = pos.quando || quandoCarta(ora), giorno = U6.Agenda.conGiorno(p.agenda);
      var c = U6.Agenda.compagnia(p.id, q, function (n) { return perNumero[n]; });
      h += '<div>Alle ' + String(ora).padStart(2, '0') + ':00' + (giorno ? ' del ' + q.settimana + 'º giorno della settimana' : '') +
        (seguoGioco() ? ' (l\'ora del gioco)' : '') + ' ' + esc(pos.lavoro || 'si trova qui') + '.</div>';
      if (c) h += '<div>' + esc(maiuscola(U6.Agenda.testoCompagnia(c))) + '.</div>';
      if (giorno) h += '<div><small>' + esc(U6.Agenda.spiega(q)) + '</small></div>';
    }
    if (p.porta) h += '<div>Porta con sé:</div>' + elencoOggetti(p.porta);
    if (p.nome) h += '<p><a href="personaggi.php#png=' + p.id + '">Nell\'album dei personaggi</a></p>' + stradaVerso('png', p.id);
    return h + rigaPosizione(pos.x, pos.y, pos.z);
  }

  function popupLuogo(l) { return '<h3>' + esc(l.nome) + '</h3>' + stradaVerso('luogo', l.en) + rigaPosizione(l.x, l.y, l.z); }

  // --- l'ora: con «Dal vivo» i personaggi stanno all'ora del gioco finche' non si sposta il cursore (decisione 10) ----
  var oraScelta = null;   // null: segue il gioco (con «Dal vivo» e un'ora nello stato); se no l'ora scelta a mano
  function oraDelGioco() { var h = /^(\d+):/.exec(stato && stato.ora || ''); return h ? +h[1] % 24 : null; }
  function seguoGioco() { return el('vivo').checked && oraScelta === null && oraDelGioco() !== null; }
  function oraCorrente() { return seguoGioco() ? oraDelGioco() : +el('ora').value; }
  function testoOra() {
    var h = oraCorrente(), parte = h < 5 ? 'notte' : h < 12 ? 'mattina' : h < 18 ? 'pomeriggio' : h < 22 ? 'sera' : 'notte';
    var gioco = seguoGioco(), hh = String(h).padStart(2, '0') + ':00';
    if (+el('ora').value !== h) el('ora').value = String(h);
    el('ora-testo').textContent = hh + ' · ' + parte + ' · ' + U6.Agenda.giorno(quandoCarta(h).settimana) + ' · ' +
      (gioco ? 'l\'ora del gioco: i personaggi stanno dove sono adesso' :
      'ora scelta: i personaggi stanno dove li porta la loro agenda a quest\'ora');
    el('ora').setAttribute('aria-valuetext', hh + (gioco ? ', l\'ora del gioco' : ', ora scelta'));
    el('apri-ora').title = 'Ora: i personaggi alle ' + hh + (gioco ? ' (l\'ora del gioco)' : ' (ora scelta)');
    el('ora-del-gioco').hidden = !(oraDelGioco() !== null && !gioco);
  }
  // il cielo dell'ora (nel rotolo «Ora»): il giorno dello stato dal vivo, se c'e', se no il 4 luglio
  function cieloScelto() {
    var d = /^(\d+)-(\d+)-/.exec(stato && stato.data || ''), giorno = d ? +d[2] : 4, h = oraCorrente();
    U6.cielo.disegna(el('cielo-scelto'), giorno, h, livello, false).catch(function () { /* niente foglio: niente cielo */ });
    el('cielo-scelto').setAttribute('aria-label', 'Il cielo alle ' + h + ':00' + (livello >= 1 && livello <= 4 ? ', sottoterra' : ''));
  }
  // l'ora e' cambiata (dal cursore, dallo stato, da «Dal vivo»): testo, personaggi, cielo. Contano anche il giorno
  // della settimana (un altro stato, un'altra partita, la mezzanotte)
  var oraDisegnata = null;
  function firmaOra() { var q = quandoCarta(oraCorrente()); return [q.ora, q.settimana].join('|'); }
  function dopoOra() {
    testoOra();
    var f = firmaOra();
    if (f !== oraDisegnata) { oraDisegnata = f; rifaiPng(); rifaiBotteghe(); cieloScelto(); rifaiRicerca(); }
    disegnaNotte();   // onda 2: anche i minuti dell'alba e del tramonto
  }

  // --- il velo della notte (onda 2) ---------------------------------------------------------------------------------
  // La luce della carta del gioco (map_window.cpp, MapWindow::updateLighting): piena di giorno (dalle 6 alle 18), il
  // buio di notte (dalle 20 alle 4) e durante l'eclissi, e un passaggio di un'ora all'alba (le 5) e al tramonto (le
  // 19). Sottoterra (i livelli 1-4) non c'e' giorno ne' notte, e il velo non c'e'; la Terra dei Gargoyle ha il cielo
  // della superficie. Sulla carta e' un retino nero 00 sopra le tessere e sotto tutto il resto (luoghi, personaggi,
  // segni e note restano chiari): un pixel di gioco su quattro nella parte piu' chiara del passaggio, uno su due (a
  // scacchi) col buio. Un retino e non una trasparenza, come la velatura del calore: i colori restano quelli della
  // tavolozza. L'ora e' quella della carta (oraCorrente: con «Dal vivo» l'ora del gioco, coi minuti e l'eclissi dello
  // stato; se no quella del cursore «Ora»). Si spegne in «Mostra»; il velo appare e svanisce dissolvendosi, salvo con
  // meno movimento (prefers-reduced-motion, mappa.css), quando cambia di colpo. Il retino sta fermo sullo schermo:
  // l'elemento copre la vista e segue la carta (posaNotte)
  var notte = { el: null, buio: -1, testo: null };
  function luceDellOra() {
    var h = oraCorrente(), m = 0, eclissi = false;
    if (seguoGioco()) {
      var o = /^(\d+):(\d+)/.exec(stato && stato.ora || '');
      if (o) m = Math.min(59, +o[2]);
      eclissi = !!(stato && stato.timer && +stato.timer[15] > 0);
    }
    var a = eclissi ? 0 : h === 19 ? 255 - 255 * m / 59 : h === 5 ? 255 * m / 59 : h > 5 && h < 19 ? 255 : 0;
    return { h: h, m: m, a: a, eclissi: eclissi, gioco: seguoGioco() };
  }
  function testoLuce(l) {
    var hh = String(l.h).padStart(2, '0') + ':' + String(l.m).padStart(2, '0');
    var che = l.eclissi ? 'eclissi, il sole è oscurato' : l.h === 5 ? 'l\'alba' : l.h === 19 ? 'il tramonto' : l.a >= 255 ? 'giorno' : 'notte';
    return (l.gioco ? 'Nel gioco sono le ' : 'All\'ora della carta, le ') + hh + ': ' + che + '.';
  }
  function posaNotte() {
    if (!notte.el) return;
    var d = mappa.getSize();
    L.DomUtil.setPosition(notte.el, mappa.containerPointToLayerPoint([0, 0]));
    notte.el.style.width = d.x + 'px';
    notte.el.style.height = d.y + 'px';
  }
  function disegnaNotte() {
    var sotto = livello >= 1 && livello <= 4, l = luceDellOra();
    var buio = !accesi.notte || sotto ? 0 : l.a >= 192 ? 0 : l.a >= 64 ? 1 : 2;
    if (!notte.el) {
      notte.el = L.DomUtil.create('div', 'velo-notte', mappa.getPane('notte'));
      notte.el.setAttribute('aria-hidden', 'true');
      mappa.on('move zoomend viewreset resize', posaNotte);
      posaNotte();
    }
    if (buio !== notte.buio) {
      notte.buio = buio;
      // spento, il retino di prima resta mentre svanisce
      if (buio) notte.el.setAttribute('data-buio', String(buio));
      notte.el.classList.toggle('acceso', buio > 0);
    }
    var t = sotto ? 'Sottoterra non c\'è né giorno né notte: il velo non c\'è.' : testoLuce(l) +
      (accesi.notte ? '' : ' Il velo è spento.');
    if (t !== notte.testo && el('nota-notte')) { notte.testo = t; el('nota-notte').textContent = t; }
  }

  // la casella e' sotto il velo della mappa esplorata (proposta 4): li' non si disegnano luoghi, personaggi e oggetti
  function velato(x, y) {
    try { return !!(esplorata.velo && esplorata.velo.velata(x, y)); } catch (e) { return false; }
  }

  // --- luoghi: il pallino e il nome, dentro lo stesso segnaposto (non un suggerimento fisso di Leaflet, che misura se
  // stesso: cinquanta misure di fila costano, sul telefono lento, quasi un secondo). I segnaposto stanno per latitudine;
  // l'Avatar e i compagni dal vivo, e le note, hanno uno scarto che li mette sopra: le scritte non li coprono
  function segnoLuogo(l) {
    return L.divIcon(L.extend({ className: 'segno-luogo', html: '<span class="pallino" data-colore="luoghi" aria-hidden="true"></span>' +
      '<span class="etichetta-luogo" aria-hidden="true">' + esc(l.nome) + '</span>' }, ancora(7 * U6.pixel())));
  }
  // si rifanno solo se cambia qualcosa (livello, velo, pixel di gioco)
  var firmaLuoghi = '';
  function costruisciLuoghi() {
    var qui = dati.luoghi.filter(function (l) { return l.z === livello && !velato(l.x, l.y); });
    var firma = livello + '|' + U6.pixel() + '|' + qui.map(function (l) { return l.en; }).join(',');
    if (firma === firmaLuoghi) return;
    firmaLuoghi = firma;
    stratoLuoghi.clearLayers();
    qui.forEach(function (l) {
      L.marker(ll(l.x, l.y), { icon: segnoLuogo(l), keyboard: false, title: l.nome })
        .bindPopup(function () { return popupLuogo(l); })
        .addTo(stratoLuoghi);
    });
  }

  // --- le botteghe (F6.6, PROGETTO_F6.md §3.8, D35 a; D38 a per lo spoiler) -----------------------------------------
  // Lo strato «Botteghe» del rotolo «Mostra», spento di serie come armi e tesori. Un segno per bottega di
  // dati/botteghe.json: l'insegna (U6.Botteghe.tesseraHtml: la tessera della sua merce, da icone.png o dal foglio degli
  // sprite) appesa sopra il posto del banco all'ora della carta, cioe' nel momento delle agende (quandoCarta: l'ora, il
  // giorno della settimana dello stato o quello chiesto). Aperta: l'insegna piena,
  // dove sta il bottegaio; chiusa: sotto il retino della carta, nel posto del banco in cui riapre, e il popup dice
  // quando («apre alle 8»); Dr Cat con Taynith vicina e' chiuso «secondo l'agenda» (U6.Agenda.compagnia). Fino allo
  // zoom 3 un pallino, verde aperta e grigio chiusa (e il popup lo dice a parole). Lo spoiler come nel libro del
  // Manuale: con «Nessuno» chi non si e' incontrato ha l'insegna senza il nome; le botteghe 'nascoste' non ci sono; il
  // velo della mappa esplorata le copre come i luoghi. I dati arrivano la prima volta che lo strato si accende; la
  // partita (api.php?azione=personaggi: chi si e' incontrato, i passi) si rilegge al piu' una volta al minuto
  var stratoBotteghe = L.layerGroup();
  var bott = { dati: null, ctx: U6.Botteghe.contesto(null), promessa: null, partita: null, letta: 0, firma: '', conosciuti: '', uccisi: {}, firmaMorti: '[]' };
  function caricaBotteghe() {
    if (!bott.promessa) {
      bott.promessa = json('botteghe').then(function (d) { bott.dati = d && Array.isArray(d.botteghe) ? d : { botteghe: [] }; },
        function () { bott.dati = { botteghe: [] }; });
    }
    return Promise.all([bott.promessa, leggiConosciuti(), U6.spoilerPronto()]);
  }
  // chi si e' incontrato e i passi della partita (api.php?azione=personaggi), al piu' una volta al minuto: per le
  // botteghe e per «Chi e' vicino» (onda 2)
  function leggiConosciuti() {
    if (Date.now() - bott.letta > 60000) {
      bott.letta = Date.now();
      bott.partita = api('personaggi').then(function (r) {
        var prima = bott.ctx;
        bott.ctx = U6.Botteghe.contesto(r && !r.errore && Array.isArray(r.partite) ? r : null);
        if (prima.partita !== bott.ctx.partita || JSON.stringify(r && r.conosciuti) !== bott.conosciuti) { bott.firma = ''; vicini.firma = ''; }
        bott.conosciuti = JSON.stringify(r && r.conosciuti);
        // onda 3 (campo.md 15): chi la partita ha visto morire non si disegna piu' (gli oggetti raccolti: togliPresi)
        var morti = {}, firmaMorti = JSON.stringify((r && r.uccisi) || []);
        ((r && r.uccisi) || []).forEach(function (n) { morti[n] = true; });
        if (firmaMorti !== bott.firmaMorti) { bott.firmaMorti = firmaMorti; bott.uccisi = morti; ridisegna(stratoPng, false); }
      }, function () { /* resta la partita di prima */ });
    }
    return bott.partita;
  }
  function livelloSpoiler() { var v = +U6.spoiler(); return v === 0 || v === 2 ? v : 1; }
  function trovaPersonaggio(n) { return perNumero[n]; }
  function spriteBotteghe() {
    return { tessera: SPRITE.tessera, foglio: SPRITE.foglio, lato: SPRITE.lato, largo: fogli.sprite ? fogli.sprite.naturalWidth : 256 };
  }
  // il lato del segno dell'insegna in px CSS (la mezza tessera con un pixel di pergamena e il filo nero), misurato
  var latoInsegna = { px: 0, lato: 0 };
  function misuraInsegna() {
    if (latoInsegna.px === U6.pixel() && latoInsegna.lato) return latoInsegna.lato;
    var prova = document.createElement('div');
    prova.className = 'segno-bottega';
    prova.style.cssText = 'position:absolute;visibility:hidden';
    prova.innerHTML = U6.tesseraHtml(608, 0.5);
    document.body.appendChild(prova);
    latoInsegna = { px: U6.pixel(), lato: prova.getBoundingClientRect().width };
    document.body.removeChild(prova);
    return latoInsegna.lato;
  }
  // l'insegna appesa sopra la casella del banco: il suo lato basso sul lato alto della casella, centrata, al pixel dello
  // schermo; fino allo zoom 3 il pallino sulla casella
  function iconaBottega(s, z) {
    var chiusa = !!(s.a && !s.a.aperta);
    if (z < ZOOM_INSEGNE) {
      return L.divIcon(L.extend({ className: 'segno-bottega-pallino', html: '<span class="pallino" data-colore="' +
        (chiusa ? 'bottega-chiusa' : 'bottega') + '" aria-hidden="true"></span>' }, ancora(7 * U6.pixel())));
    }
    var lato = misuraInsegna(), ps = 1 / densita(), cella = Math.pow(2, z) / 4;
    return L.divIcon({ className: 'segno-bottega' + (chiusa ? ' chiusa' : ''), iconSize: [lato, lato],
      iconAnchor: [Math.round(lato / 2 / ps) * ps, Math.round((lato + cella / 2) / ps) * ps],
      html: U6.Botteghe.tesseraHtml(s.b, bott.dati, 0.5, spriteBotteghe()) });
  }
  // lo stato della bottega a parole, all'ora della carta: «Alle 03:00: chiusa, apre alle 8.»
  function testoBottega(b, a, q, l) {
    var p = perNumero[b.png], giorno = U6.Botteghe.colGiorno(b, p, trovaPersonaggio);
    var t = !a ? 'l\'ora non si sa' : U6.Botteghe.testoStato(a,
      !!a.compagnia && !(bott.ctx.noto(a.compagnia.con) || l === 2));
    return 'Alle ' + String(q.ora).padStart(2, '0') + ':00' + (giorno ? ' del ' + q.settimana + 'º giorno della settimana' : '') +
      (seguoGioco() ? ' (l\'ora del gioco)' : '') + ': ' + t + '.';
  }
  // il popup: chi, l'insegna e la citta', aperta o chiusa e quando cambia, le ore al banco, le prime voci del listino,
  // il listino completo nel Manuale e la scheda nell'album. Chi ha l'agenda col giorno e viaggia (gli zingari, Mandrake)
  // ha la citta' in cui sta l'insegna (U6.Botteghe.luogoDi, la zona delle dodici citta' come l'album), non quella della
  // bottega, e il giro della settimana
  var VOCI_POPUP = 4;
  function popupBottega(b) {
    var q = quandoCarta(oraCorrente()), l = livelloSpoiler(), vista = U6.Botteghe.vista(b, l, bott.ctx.noto, bott.ctx.fatto);
    var p = perNumero[b.png] || null, a = U6.Botteghe.adesso(b, p, q, trovaPersonaggio), ins = U6.Botteghe.insegna(b, bott.dati);
    var d = a && a.dove || U6.Botteghe.posto(b, p, null) || { x: 0, y: 0, z: livello };
    var colGiorno = !!(p && U6.Agenda.conGiorno(p.agenda)), qui = colGiorno ? U6.Botteghe.luogoDi(d, dati.luoghi, true) : null;
    var giro = colGiorno ? U6.Botteghe.giro(b, p, trovaPersonaggio, dati.luoghi, a && a.settimana) : [];
    var h = '<h3>' + esc(vista === 'anonima' ? '???' : b.nome) + '</h3><div>' +
      esc((vista !== 'anonima' && b.mestiere ? maiuscola(String(b.mestiere)) : ins.nome) + ' · ' + (qui ? qui.nome : b.citta)) + '</div>';
    if (vista === 'anonima') {
      return h + '<div>' + esc(testoBottega(b, a, q, l)) + '</div><div><small>Non l\'avete ancora incontrato: il listino si vede quando lo conoscete ' +
        '(livello di spoiler «Nessuno»).</small></div>' + stradaVerso('bottega', b.png) + rigaPosizione(d.x, d.y, d.z);
    }
    h += '<div>' + esc(testoBottega(b, a, q, l)) + '</div>';
    if (a) h += '<div><small>Al banco ' + esc(U6.Botteghe.testoOre(a.settimana)) + '.</small></div>';
    if (U6.Botteghe.viaggia(giro)) h += '<div><small>Viaggia ' + esc(U6.Botteghe.testoGiro(giro)) + '.</small></div>';
    if (a && p && U6.Agenda.conGiorno(p.agenda)) h += '<div><small>' + esc(U6.Agenda.spiega(q)) + '</small></div>';
    var v = U6.Botteghe.voci(b, l, bott.ctx.fatto), prime = v.voci.slice(0, VOCI_POPUP), altre = v.voci.length - prime.length + v.nascoste;
    if (prime.length) {
      h += '<ul class="listino-popup">' + prime.map(function (x) {
        var cifra = x.modo === 'nome' ? '—' : U6.Botteghe.cifra(x.v), n = /^\d+$/.test(cifra) ? U6.Botteghe.monete(cifra) : cifra;
        return '<li>' + esc(U6.Botteghe.cosa(x.v)) + ': ' + esc(x.v.tipo === 'compra' ? 'compra a ' + n : n) + '</li>';
      }).join('') + '</ul>';
    }
    if (altre > 0) h += '<div><small>' + (altre === 1 ? 'E un\'altra voce.' : 'E altre ' + altre + ' voci.') + '</small></div>';
    h += '<p><a href="manuale.php#n' + b.png + '">Il listino nel Manuale</a> · <a href="personaggi.php#png=' + b.png + '">Nell\'album dei personaggi</a></p>' + stradaVerso('bottega', b.png);
    return h + rigaPosizione(d.x, d.y, d.z);
  }
  // le insegne del livello all'ora della carta; si rifanno solo se cambia qualcosa (ora, giorno, regola, livello, zoom
  // piccolo o grande, pixel di gioco, spoiler, velo, partita)
  function rifaiBotteghe() {
    if (strade) strade.rifai();   // onda 4: i nomi delle botteghe accanto alle porte seguono la stessa ora
    if (!accesi.botteghe) {
      if (bott.firma) { stratoBotteghe.clearLayers(); bott.firma = ''; }
      return;
    }
    if (!bott.dati) { caricaBotteghe().then(rifaiBotteghe); return; }
    var q = quandoCarta(oraCorrente()), l = livelloSpoiler(), z = mappa.getZoom(), segni = [];
    bott.dati.botteghe.forEach(function (b) {
      var vista = U6.Botteghe.vista(b, l, bott.ctx.noto, bott.ctx.fatto);
      if (vista === 'nascosta') return;
      var p = perNumero[b.png] || null, a = U6.Botteghe.adesso(b, p, q, trovaPersonaggio), d = a ? a.dove : U6.Botteghe.posto(b, p, null);
      if (!d || d.z !== livello || velato(d.x, d.y)) return;
      segni.push({ b: b, vista: vista, a: a, d: d });
    });
    var firma = [livello, z < ZOOM_INSEGNE ? 'p' : 'i' + z, U6.pixel(), densita(), l, q.ora, q.settimana, bott.ctx.partita].join('|') + '|' +
      segni.map(function (s) { return s.b.png + ':' + s.vista + ':' + (s.a && s.a.aperta ? 1 : 0) + ':' + s.d.x + ',' + s.d.y; }).join(',');
    if (firma === bott.firma) return;
    bott.firma = firma;
    stratoBotteghe.clearLayers();
    segni.forEach(function (s) {
      var nome = s.vista === 'anonima' ? '???' : s.b.nome, chiusa = s.a && !s.a.aperta;
      L.marker(ll(s.d.x, s.d.y), { icon: iconaBottega(s, z), keyboard: false, zIndexOffset: -500,
        title: nome + ' · ' + U6.Botteghe.insegna(s.b, bott.dati).nome + (s.a ? (chiusa ? ' · chiusa' : ' · aperta') : '') })
        .bindPopup(function () { return popupBottega(s.b); })
        .addTo(stratoBotteghe);
    });
  }

  // --- «Chi è vicino» (onda 2) ---------------------------------------------------------------------------------------
  // Le persone che, secondo le loro agende (dati/personaggi.json, U6.Agenda) all'ora del gioco, stanno vicino alla
  // compagnia: sullo stesso livello e a non piu' di VICINO passi (in diagonale come in dritto, circa tre schermate del
  // gioco, come «Adesso» del Diario) dall'ultima posizione nota dell'Avatar. Solo chi ha un nome e non e' nella
  // compagnia; con lo spoiler «Nessuno» e «Prudente» solo chi si e' gia' incontrato (come la pagina Personaggi: chi non
  // si conosce e' «???»), e degli altri si dice soltanto quanti sono. Dalla persona piu' vicina; la riga porta alla
  // persona sulla carta, «scheda» al suo album. Il rotolo si rifa' solo quando cambia qualcosa (la posizione, l'ora,
  // lo spoiler, chi si conosce), cosi' il fuoco resta; il titolo del comando dice quanti sono anche a rotolo chiuso.
  // Le agende dicono dove una persona dovrebbe stare: il rotolo lo dice ("secondo le agende")
  var VICINO = 32, PIU_VICINI = 12;
  var DIREZIONI = ['est', 'sud-est', 'sud', 'sud-ovest', 'ovest', 'nord-ovest', 'nord', 'nord-est'];
  var vicini = { firma: '', titolo: '', lista: [] };
  // la direzione sulla carta (y cresce verso sud), a otto punte
  function direzione(dx, dy) {
    if (!dx && !dy) return '';
    return DIREZIONI[(Math.round(Math.atan2(dy, dx) / (Math.PI / 4)) + 8) % 8];
  }
  function calcolaVicini() {
    if (!stato || stato.x == null || stato.z == null) return null;
    var q = U6.Agenda.quando(stato, {}), l = livelloSpoiler(), av = { x: +stato.x, y: +stato.y, z: +stato.z }, inCompagnia = { 1: true };
    (stato.compagnia || []).forEach(function (c) { if (c && c.n != null) inCompagnia[c.n] = true; });
    var noti = [], ignoti = 0;
    dati.personaggi.forEach(function (p) {
      if (!p || !p.nome || inCompagnia[p.id]) return;
      var pos = U6.Agenda.dove(p, q);
      if (pos.x == null || pos.z !== av.z) return;
      var dx = pos.x - av.x, dy = pos.y - av.y, passi = Math.max(Math.abs(dx), Math.abs(dy));
      if (passi > VICINO) return;
      if (l < 2 && !bott.ctx.noto(p.id)) { ignoti++; return; }
      noti.push({ p: p, pos: pos, passi: passi, dir: direzione(dx, dy), lavoro: pos.voce ? LAVORI[pos.voce[2]] || null : null });
    });
    noti.sort(function (a, b) { return a.passi - b.passi || (a.p.nome < b.p.nome ? -1 : 1); });
    return { q: q, av: av, noti: noti, ignoti: ignoti, l: l };
  }
  function distanzaVicino(v) {
    if (!v.passi) return 'proprio qui';
    return (v.passi === 1 ? 'un passo' : v.passi + ' passi') + ' a ' + v.dir;
  }
  function disegnaVicini(forza) {
    var r = calcolaVicini(), b = el('apri-vicini'), n = r ? r.noti.length : 0;
    var titolo = 'Vicini: ' + (!r ? 'nessuna posizione nota della compagnia' : n ? (n === 1 ? 'una persona' : n + ' persone') +
      (r.l < 2 ? ' di vostra conoscenza' : '') + ' qui vicino, secondo le agende' : 'nessuno qui vicino, secondo le agende');
    if (titolo !== vicini.titolo) { vicini.titolo = titolo; b.title = titolo; }
    if (el('pannello-vicini').hidden) { vicini.firma = ''; return; }
    var firma = !r ? 'nessuno' : JSON.stringify([r.av, r.q.ora, r.q.settimana, r.l, r.ignoti, attivo, stato.ora,
      r.noti.map(function (v) { return [v.p.id, v.passi, v.dir, v.lavoro]; })]);
    if (firma === vicini.firma && !forza) return;
    vicini.firma = firma;
    vicini.lista = r ? r.noti : [];
    var c = el('vicini-contenuto'), fuoco = c.contains(document.activeElement) ? document.activeElement.getAttribute('data-vicino') : null, h;
    if (!r) {
      h = '<p class="nota-grigia">Non si sa ancora dov\'è la compagnia: avviate il gioco con gioca.sh, e qui compariranno le persone che le stanno vicino.</p>';
    } else {
      var o = /^(\d+):(\d+)/.exec(stato.ora || ''), hh = o ? o[1].padStart(2, '0') + ':' + o[2] : null;
      h = '<p class="nota-grigia">' + (hh ? (attivo ? 'Alle ' + hh + ' in Britannia' : 'All\'ultima ora nota del gioco, le ' + hh) : 'A un\'ora che non si sa') +
        ', a meno di ' + VICINO + ' passi dalla compagnia, secondo le loro agende:</p>';
      if (n) {
        h += '<ul class="lista-vicini">' + r.noti.slice(0, PIU_VICINI).map(function (v, i) {
          var cosa = [v.lavoro, distanzaVicino(v)].filter(Boolean).join(' · ');
          return '<li><button type="button" class="vicino come-link" data-vicino="' + i + '" title="' + esc(v.p.nome + ' sulla carta') + '">' +
            htmlFigura(figuraPng(v.p), TESSERA_AVATAR, 1) + '<span class="nome-vicino">' + esc(v.p.nome) + '</span>' +
            '<span class="dove-vicino">' + esc(cosa) + '</span></button>' +
            '<a class="scheda-vicino" href="personaggi.php#png=' + (+v.p.id) + '" data-vicino-scheda="' + i + '" aria-label="' + esc('La scheda di ' + v.p.nome) + '">scheda</a></li>';
        }).join('') + '</ul>';
        if (n > PIU_VICINI) h += '<p class="nota-grigia">E ' + (n - PIU_VICINI === 1 ? 'un\'altra persona' : 'altre ' + (n - PIU_VICINI) + ' persone') + ' più lontano.</p>';
      } else {
        h += '<p>' + (r.l < 2 ? 'Nessuno di vostra conoscenza, qui intorno.' : 'Nessuno, qui intorno.') + '</p>';
      }
      if (r.ignoti) {
        h += '<p class="nota-grigia">' + (n ? 'E ' : 'Ma ') + (r.ignoti === 1 ? 'una persona che non avete ancora incontrato' : r.ignoti + ' persone che non avete ancora incontrato') +
          (r.l === 1 ? ': lo spoiler «Tutto» ' + (r.ignoti === 1 ? 'la' : 'le') + ' mostra.' : '.') + '</p>';
      }
    }
    c.innerHTML = h;
    if (fuoco !== null) { var f = c.querySelector('[data-vicino="' + fuoco + '"]') || c.querySelector('.vicino') || el('pannello-vicini').querySelector('.chiudi-strumento'); if (f) f.focus(); }
  }
  // un clic su una persona: la carta su di lei, all'ora del gioco, e la sua scheda sulla carta
  el('vicini-contenuto').addEventListener('click', function (e) {
    var b = e.target.closest('button.vicino'), v = b && vicini.lista[+b.getAttribute('data-vicino')];
    if (!v) return;
    // la carta torna all'ora del gioco, quella del rotolo (senza «Dal vivo» la si mette sul cursore)
    if (!seguoGioco() && oraDelGioco() !== null) {
      giornoScelto = null;
      if (el('vivo').checked) oraScelta = null;
      else { oraScelta = oraDelGioco(); el('ora').value = String(oraScelta); }
      dopoOra();
    }
    var pos = oraAttivita(v.p, oraCorrente());
    if (pos.z !== livello) impostaLivello(pos.z, { x: pos.x, y: pos.y, z: Math.max(mappa.getZoom(), 6) });
    else mappa.setView(ll(pos.x, pos.y), Math.max(mappa.getZoom(), 6));
    if (nelCassetto()) apriCassetto(false);
    setTimeout(function () { apriScheda({ tipo: 'png', v: { p: v.p } }); }, 300);
  });
  document.addEventListener('u6:spoiler', function () { vicini.firma = ''; disegnaVicini(); });

  // --- i personaggi all'ora corrente: un GridLayer di canvas nel piano 'png' ------------------------------------------
  // Fino allo zoom 4 un pallino (0f col nome, a9 senza), dal 5 lo sprite rivolto in basso col contorno 00 di un pixel
  // della tessera (decisioni 5 e 7); gli attori di piu' tessere (draghi, cavalli) interi, coi loro pezzi. Da vicino
  // (6-8) lo sprite ha la scala della carta; allo zoom 5 un pixel della tessera e' il numero intero di pixel dello
  // schermo piu' vicino a 1 px CSS. Le mappe ad alta risoluzione hanno gia' disegnati i personaggi nella posizione
  // della partita nuova (verificato): quelli col contorno sono dove stanno all'ora scelta; i «fantasmi» restano
  // (decisione 11). Nessun segnaposto nel DOM: il nome al passaggio e la scheda al clic li trova sottoIlPuntatore()
  var png = { lista: [], blocchi: {} };
  function rifaiPng() {
    var ora = oraCorrente(), lista = [];
    dati.personaggi.forEach(function (p) {
      var pos = oraAttivita(p, ora);
      if (pos.z !== livello) return;
      lista.push({ p: p, pos: pos, x: pos.x, y: pos.y, fig: figuraPng(p), nome: p.nome || maiuscola(p.tipo) });
    });
    lista.sort(function (a, b) { return a.y - b.y || a.x - b.x; });
    var blocchi = {};
    lista.forEach(function (v) { var k = (v.x >> 4) + ',' + (v.y >> 4); (blocchi[k] = blocchi[k] || []).push(v); });
    png = { lista: lista, blocchi: blocchi };
    ridisegnaStrati(true, false);
  }
  // I ridisegni degli strati su canvas, raccolti in uno per fotogramma: all'avvio e dal vivo arrivano insieme piu'
  // cause (il livello, l'ora del gioco, il velo, le preferenze), e ognuna rifaceva da capo tutte le tessere
  // (revisione F5.4, difetto 1: sette volte i personaggi e sei gli oggetti all'avvio). Uno strato appena messo sulla
  // carta ha gia' le tessere di adesso: il ridisegno chiesto prima si toglie, e cosi' quello chiesto subito dopo nello
  // stesso giro di codice (le tessere nuove si disegnano alla fine del giro, coi dati di allora: fogliPronti.then)
  // Il ridisegno rifa' il disegno sulle tele che ci sono gia' (niente tessere nuove da creare e da mettere nel DOM:
  // a densita' 3 sono tele di 768x768); da capo (redraw di Leaflet) solo con daCapo o se e' cambiata la densita'
  var daRifare = { png: false, oggetti: false, daCapo: false }, appenaMesso = { png: false, oggetti: false }, fotogrammaRifare = 0;
  function ridisegnaStrati(personaggi, oggetti, daCapo) {
    if (personaggi && !appenaMesso.png) daRifare.png = true;
    if (oggetti && !appenaMesso.oggetti) daRifare.oggetti = true;
    if (daCapo && (daRifare.png || daRifare.oggetti)) daRifare.daCapo = true;
    if (!daRifare.png && !daRifare.oggetti) return;
    if (fotogrammaRifare) return;
    fotogrammaRifare = requestAnimationFrame(function () {
      fotogrammaRifare = 0;
      var r = daRifare;
      daRifare = { png: false, oggetti: false, daCapo: false };
      if (r.png) ridisegna(stratoPng, r.daCapo);
      if (r.oggetti) ridisegna(stratoOggetti, r.daCapo);
    });
  }
  function ridisegna(strato, daCapo) {
    if (!mappa.hasLayer(strato)) return;
    var tessere = strato._tiles;   // Leaflet 1.9 (assets/leaflet): { chiave: { el, coords, current } }
    if (daCapo || !tessere || strato._densita !== densita()) { strato.redraw(); return; }
    Object.keys(tessere).forEach(function (k) {
      var t = tessere[k], tela = t && t.el;
      if (!tela || !tela.getContext) return;
      tela.getContext('2d').clearRect(0, 0, tela.width, tela.height);
      strato.options.disegna(tela, t.coords);
    });
  }
  function nelRiquadro(blocchi, x0, y0, x1, y1, filtro) {
    var fuori = [];
    for (var by = (y0 >> 4); by <= (y1 >> 4); by++) {
      for (var bx = (x0 >> 4); bx <= (x1 >> 4); bx++) {
        (blocchi[bx + ',' + by] || []).forEach(function (v) {
          if (v.x >= x0 && v.x <= x1 && v.y >= y0 && v.y <= y1 && (!filtro || filtro(v))) fuori.push(v);
        });
      }
    }
    return fuori.sort(function (a, c) { return a.y - c.y || a.x - c.x; });
  }
  function pngVisibile(v) { return !velato(v.x, v.y) && !(v.p && bott.uccisi[v.p.id]); }
  // la figura di un PNG: la sua tessera se sprite.json ne da' una propria (png), se no quella del suo oggetto
  function figuraPng(p) {
    var t = SPRITE.png[p.id];
    return t != null && haTessera(+t) ? figuraTessera(+t) : figuraOggetto(p.o);
  }
  // il pallino a pixel: 7x7 unita' (--px di .pallino in mappa.css, qui un pixel intero dello schermo per unita')
  function pallino(ctx, x, y, u, colore) {
    ctx.fillStyle = CONTORNO;
    ctx.fillRect(x + 2 * u, y, 3 * u, 7 * u); ctx.fillRect(x + u, y + u, 5 * u, 5 * u); ctx.fillRect(x, y + 2 * u, 7 * u, 3 * u);
    ctx.fillStyle = colore;
    ctx.fillRect(x + 2 * u, y + u, 3 * u, 5 * u); ctx.fillRect(x + u, y + 2 * u, 5 * u, 3 * u);
  }
  // quanti pixel dello schermo per pixel della tessera, allo zoom z: da vicino la scala della carta, allo zoom 5 il
  // pixel intero piu' vicino a 1 px CSS
  function scalaSprite(z) {
    var d = densita();
    return z >= ZOOM_CORNICI ? Math.max(1, Math.round(Math.pow(2, z - ZOOM_CORNICI) * d)) : Math.max(1, Math.round(d));
  }
  // l'angolo in alto a sinistra (in pixel dello schermo del canvas che comincia alla casella x0, y0; cella = px CSS per
  // casella) della tessera della casella x, y, a S pixel dello schermo per pixel della tessera: da vicino la casella
  // stessa, piu' in la' i 16 pixel della tessera centrati sulla casella
  function angoloCasella(x, y, x0, y0, cella, d, z, S) {
    if (z >= ZOOM_CORNICI) {
      var cs = Math.round(cella * d), scarto = Math.floor((cs - 16 * S) / 2);
      return { x: Math.round((x - x0) * cella * d) + scarto, y: Math.round((y - y0) * cella * d) + scarto };
    }
    return { x: Math.round((x + 0.5 - x0) * cella * d - 8 * S), y: Math.round((y + 0.5 - y0) * cella * d - 8 * S) };
  }
  function disegnaPng(canvas, coords) {
    var d = densita(), z = coords.z, cella = Math.pow(2, z) / 4, n = 256 / cella;
    var x0 = coords.x * n, y0 = coords.y * n, ctx = canvas.getContext('2d');
    ctx.imageSmoothingEnabled = false;
    var m = Math.ceil(48 / cella) + 2;   // i segni sporgono dalla loro casella (le figure fino a due caselle): anche i vicini
    var u = Math.max(1, Math.round(d)), S = z >= ZOOM_SPRITE ? scalaSprite(z) : 0;
    nelRiquadro(png.blocchi, x0 - m, y0 - m, x0 + n + m, y0 + n + m, pngVisibile).forEach(function (v) {
      if (S && v.fig) {
        var c = angoloCasella(v.x, v.y, x0, y0, cella, d, z, S);
        posa(ctx, v.fig, 1, c.x, c.y, S);
        return;
      }
      // da lontano, o senza la tessera: il pallino
      var cx = (v.x + 0.5 - x0) * cella * d, cy = (v.y + 0.5 - y0) * cella * d;
      pallino(ctx, Math.round(cx - 3.5 * u), Math.round(cy - 3.5 * u), u, v.p.nome ? COLORI_CAT.personaggi : COLORE_CREATURA);
    });
  }
  var StratoCanvas = L.GridLayer.extend({
    createTile: function (coords, fatto) {
      var tile = document.createElement('canvas'), dim = this.getTileSize(), d = densita(), disegna = this.options.disegna;
      tile.width = Math.round(dim.x * d); tile.height = Math.round(dim.y * d);
      this._densita = d;   // la densita' delle tele: se cambia, il ridisegno si fa da capo (ridisegna)
      fogliPronti.then(function () { disegna(tile, coords); fatto(null, tile); }, function () { fatto(null, tile); });
      return tile;
    }
  });
  var stratoPng = new StratoCanvas({ pane: 'png', tileSize: 256, minZoom: 0, maxZoom: 8, noWrap: true,
    updateWhenZooming: false, keepBuffer: 2, disegna: disegnaPng, className: 'strato-canvas' });

  // --- gli oggetti: un GridLayer di canvas nel piano 'oggetti' -----------------------------------------------------
  // Da lontano (fino allo zoom 3) un pallino del colore della categoria, come i personaggi; agli zoom 4 e 5 la loro
  // tessera, un pixel dello schermo intero per pixel; da vicino (6-8), dove la tessera e' gia' sulla carta, le quattro
  // squadre del colore della categoria col contorno 00 (decisione 4). A blocchi di 16x16 caselle, in ordine di y e x:
  // quelli piu' in basso coprono quelli piu' in alto, come nel gioco. Gli oggetti della carta sono gia' un oggetto per
  // pezzo: la loro figura e' la tessera (con le doppie), non i pezzi degli attori
  var blocchiOggetti = {};
  function blocchiDi(lv) {
    if (blocchiOggetti[lv]) return blocchiOggetti[lv];
    var b = {};
    (dati.oggetti[lv] || []).slice().sort(function (a, c) { return a.y - c.y || a.x - c.x; }).forEach(function (o) {
      var k = (o.x >> 4) + ',' + (o.y >> 4);
      (b[k] = b[k] || []).push(o);
    });
    return (blocchiOggetti[lv] = b);
  }
  function oggettoAcceso(o) { return !!accesi[o.c] && quantiDi(o) > 0 && !velato(o.x, o.y); }
  function figuraCarta(o) { var t = tesseraDi(o.o); return t != null && haTessera(t) ? figuraTessera(t) : null; }
  // gli angoli della cornice di una casella: quattro squadre lunghe 4 pixel della tessera, spesse 1, col contorno 00
  function angoli(ctx, x, y, w, h, u, colore) {
    var l = 4 * u;
    [[CONTORNO, u], [colore, 0]].forEach(function (p) {
      var e = p[1];
      ctx.fillStyle = p[0];
      ctx.fillRect(x - e, y - e, l + 2 * e, u + 2 * e); ctx.fillRect(x - e, y - e, u + 2 * e, l + 2 * e);
      ctx.fillRect(x + w - l - e, y - e, l + 2 * e, u + 2 * e); ctx.fillRect(x + w - u - e, y - e, u + 2 * e, l + 2 * e);
      ctx.fillRect(x - e, y + h - u - e, l + 2 * e, u + 2 * e); ctx.fillRect(x - e, y + h - l - e, u + 2 * e, l + 2 * e);
      ctx.fillRect(x + w - l - e, y + h - u - e, l + 2 * e, u + 2 * e); ctx.fillRect(x + w - u - e, y + h - l - e, u + 2 * e, l + 2 * e);
    });
  }
  // la cornice intorno alle caselle della figura dell'oggetto (una sola casella senza figura)
  function cornice(ctx, o, x0, y0, cella, d) {
    var f = figuraCarta(o) || { x0: 0, y0: 0, w: 1, h: 1 }, s = Math.round(cella * d), u = Math.max(1, Math.round(s / 16));
    var sx = Math.round((o.x + f.x0 - x0) * cella * d), sy = Math.round((o.y + f.y0 - y0) * cella * d);
    angoli(ctx, sx, sy, Math.round((o.x + f.x0 + f.w - x0) * cella * d) - sx, Math.round((o.y + f.y0 + f.h - y0) * cella * d) - sy, u,
      COLORI_CAT[o.c] || COLORI_CAT.altro);
  }
  function disegnaOggetti(canvas, coords) {
    var d = densita(), z = coords.z, cella = Math.pow(2, z) / 4, n = 256 / cella;
    var x0 = coords.x * n, y0 = coords.y * n, ctx = canvas.getContext('2d'), b = blocchiDi(livello);
    ctx.imageSmoothingEnabled = false;
    var K = Math.max(1, Math.round(d));
    if (z < ZOOM_OGGETTI) {
      var mm = Math.ceil(4 * K / d / cella) + 1;
      nelRiquadro(b, x0 - mm, y0 - mm, x0 + n + mm, y0 + n + mm, oggettoAcceso).forEach(function (o) {
        var cx = (o.x + 0.5 - x0) * cella * d, cy = (o.y + 0.5 - y0) * cella * d;
        pallino(ctx, Math.round(cx - 3.5 * K), Math.round(cy - 3.5 * K), K, COLORI_CAT[o.c] || COLORI_CAT.altro);
      });
    } else if (z < ZOOM_CORNICI) {
      var m = Math.ceil(48 * K / d / cella) + 1;
      nelRiquadro(b, x0 - m, y0 - m, x0 + n + m, y0 + n + m, oggettoAcceso).forEach(function (o) {
        var f = figuraCarta(o);
        if (!f) { cornice(ctx, o, x0, y0, cella, d); return; }
        var c = angoloCasella(o.x, o.y, x0, y0, cella, d, z, K);
        posa(ctx, f, 0, c.x, c.y, K);
      });
    } else {
      nelRiquadro(b, x0 - 2, y0 - 2, x0 + n + 2, y0 + n + 2, oggettoAcceso).forEach(function (o) {
        cornice(ctx, o, x0, y0, cella, d);
      });
    }
  }
  var stratoOggetti = new StratoCanvas({ pane: 'oggetti', tileSize: 256, minZoom: 0, maxZoom: 8, noWrap: true,
    updateWhenZooming: false, keepBuffer: 2, disegna: disegnaOggetti, className: 'strato-canvas' });
  [['png', stratoPng], ['oggetti', stratoOggetti]].forEach(function (s) {
    s[1].on('add', function () {
      daRifare[s[0]] = false;
      appenaMesso[s[0]] = true;
      Promise.resolve().then(function () { appenaMesso[s[0]] = false; });
    });
  });

  function oggettiAccesi() {
    return dati.categorie.some(function (c) { return accesi[c[0]]; });
  }
  function mostraStrati() {
    var z = mappa.getZoom();
    if (stratoPorte) {
      if (accesi.porte && !mappa.hasLayer(stratoPorte)) mappa.addLayer(stratoPorte);
      if (!accesi.porte && mappa.hasLayer(stratoPorte)) mappa.removeLayer(stratoPorte);
    }
    mappa.getContainer().classList.toggle('etichette-nascoste', z < 3);
    [[stratoLuoghi, accesi.luoghi], [stratoPng, accesi.personaggi], [stratoOggetti, oggettiAccesi()],
      [stratoNote, accesi.note], [stratoBotteghe, accesi.botteghe]].forEach(function (s) {
      if (s[1] && !mappa.hasLayer(s[0])) mappa.addLayer(s[0]);
      if (!s[1] && mappa.hasLayer(s[0])) mappa.removeLayer(s[0]);
    });
    U6.Disegno.visibile(accesi.disegni !== false);
  }
  // il velo e' cambiato (la carta coperta, o il velo messo o tolto): luoghi, personaggi e oggetti sotto di lui escono o
  // tornano
  function dopoVelo() {
    costruisciLuoghi();
    rifaiBotteghe();
    ridisegnaStrati(true, true);
    if (stratoPorte) ridisegna(stratoPorte, false);
    nascondiSotto();
  }

  // --- «Come ci arrivo», le porte e le insegne (onda 4, assets/strade.js) -------------------------------------------
  // Il modulo ha il rotolo, la ricerca delle mete, il disegno della strada e quello delle porte (nel piano degli oggetti,
  // sotto le loro tessere); qui gli si da' cio' che sa la Mappa: la carta, lo stato dal vivo, chi si conosce, il velo, le
  // botteghe all'ora della carta
  var strade = null, stratoPorte = null;
  function stradaVerso(tipo, chiave) { return strade ? strade.pulsante(tipo, chiave) : ''; }
  function bottegaPerStrada(b) {
    if (!bott.dati) return null;
    var l = livelloSpoiler(), vista = U6.Botteghe.vista(b, l, bott.ctx.noto, bott.ctx.fatto);
    if (vista === 'nascosta' || bott.uccisi[b.png]) return null;
    var p = perNumero[b.png] || null, a = U6.Botteghe.adesso(b, p, quandoCarta(oraCorrente()), trovaPersonaggio), dove = a ? a.dove : U6.Botteghe.posto(b, p, null);
    var viaggia = !!(p && U6.Agenda.conGiorno(p.agenda)), qui = viaggia && dove ? U6.Botteghe.luogoDi(dove, dati.luoghi, true) : null;
    return { b: b, dove: dove, anonima: vista === 'anonima', viaggia: viaggia, luogo: qui ? qui.nome : b.citta, chiusa: !!(a && !a.aperta),
      stato: a ? U6.Botteghe.testoStato(a, !!a.compagnia && !(bott.ctx.noto(a.compagnia.con) || l === 2)) : '',
      insegna: U6.Botteghe.insegna(b, bott.dati).nome + (vista === 'anonima' ? '' : ' di ' + b.nome) };
  }
  // quanto della carta copre il rotolo «Come ci arrivo», in px: a destra o, sul telefono, in basso
  function ingombro() {
    var p = el('pannello-strada').getBoundingClientRect(), c = mappa.getContainer().getBoundingClientRect(), o = { destra: 0, sotto: 0 };
    if (!p.width) return o;
    if (p.width > c.width * 0.6) { if (p.top - c.top > c.height * 0.25) o.sotto = Math.max(0, c.bottom - p.top); }
    else o.destra = Math.max(0, c.right - p.left);
    return o;
  }
  // «Mostratemelo» della guida del pellegrino: il punto della voce, la strada per arrivarci e il ritorno alla guida
  function popupGuida(g) {
    if (g.punto.z !== livello) return;
    L.popup({ autoPan: false }).setLatLng(ll(g.punto.x, g.punto.y)).setContent('<h3>' + esc(g.titolo) + '</h3><p>' + esc(U6.maiuscola(g.punto.nome)) + '.</p>' +
      (strade ? '<p><a href="index.php?strada=' + encodeURIComponent('guida:' + g.id) + '">Come ci arrivo</a></p>' : '') +
      '<p><a href="guida.php#' + esc(g.id) + '">Alla guida</a></p>').openOn(mappa);
  }
  var statoIniziale = null;
  function avviaStrade() {
    if (!modulo('Strade', 'avvia')) return;
    strade = U6.Strade.avvia({
      L: L, mappa: mappa, ll: ll, renderer: rendererVia, livelli: LIVELLI, luoghi: dati.luoghi, luoghiEn: luoghiEn, personaggi: dati.personaggi, perNumero: perNumero,
      livello: function () { return livello; }, spoiler: livelloSpoiler, stato: function () { return stato || statoIniziale; }, attivo: function () { return attivo; },
      velata: function (x, y, z) { return sottoIlVelo({ x: x, y: y, lv: z }); },
      velo: function () { return veloAcceso() && typeof esplorata.velo.carica === 'function' ? esplorata.velo.carica() : Promise.resolve(true); },
      noto: function (n) { return bott.ctx.noto(n); }, morto: function (n) { return !!bott.uccisi[n]; },
      inCompagnia: function (n) { return n === 1 || ((stato && stato.compagnia) || []).some(function (m) { return m && m.n === n; }); },
      dove: function (p) { return oraAttivita(p, oraCorrente()); },
      caricaBotteghe: caricaBotteghe, botteghePronte: function () { return !!bott.dati; }, botteghe: function () { return bott.dati ? bott.dati.botteghe : []; },
      bottega: bottegaPerStrada, popupBottega: popupBottega, figura: function (p) { return htmlFigura(figuraPng(p), TESSERA_AVATAR, 1); },
      figuraBottega: function (b) { return U6.Botteghe.tesseraHtml(b, bott.dati, 1, spriteBotteghe()); },
      acceso: function () { return !!accesi.porte; }, ridisegna: function () { if (stratoPorte) ridisegna(stratoPorte, false); },
      apri: function () { if (el('pannello-strada').hidden) strumento('pannello-strada', true); },
      vai: function (x, y, z, zoom) {
        var zz = Math.max(mappa.getZoom(), zoom), cella = Math.pow(2, zz) / 4, i = ingombro();
        x += i.destra / 2 / cella; y += i.sotto / 2 / cella;
        if (z !== livello) impostaLivello(z, { x: x, y: y, z: zz });
        else mappa.setView(ll(x, y), zz);
      },
      inquadra: function (lv, punti) { inquadraPunti(lv, punti, ingombro()); }, annuncia: annuncia
    });
    el('apri-strada').hidden = false;
    stratoPorte = new StratoCanvas({ pane: 'oggetti', tileSize: 256, minZoom: U6.Strade.ZOOM_PORTE, maxZoom: 8, noWrap: true, zIndex: 0,
      updateWhenZooming: false, keepBuffer: 2, disegna: strade.porte, className: 'strato-canvas' });
  }

  // --- sotto il puntatore: il nome, il bersaglio del gioco, la scheda al clic ---------------------------------------
  // Si cerca sui dati, non nel DOM: il personaggio (o l'oggetto) il cui segno disegnato contiene il punto, quello piu'
  // in basso se si coprono (e' disegnato sopra); prima i personaggi, che stanno sopra gli oggetti. Il riquadro e' in px
  // CSS del contenitore della carta
  function riquadroSegno(x, y, fig, z, tipo) {
    var c = mappa.latLngToContainerPoint(ll(x, y)), d = densita(), cella = Math.pow(2, z) / 4;
    var pallinoQui = !fig || (tipo === 'png' ? z < ZOOM_SPRITE : z < ZOOM_OGGETTI);
    if (tipo === 'ogg' && z >= ZOOM_CORNICI) {   // da vicino: le caselle della cornice
      var f = fig || { x0: 0, y0: 0, w: 1, h: 1 };
      return { x0: c.x - cella / 2 + f.x0 * cella, y0: c.y - cella / 2 + f.y0 * cella,
        x1: c.x - cella / 2 + (f.x0 + f.w) * cella, y1: c.y - cella / 2 + (f.y0 + f.h) * cella };
    }
    if (pallinoQui) {
      var r = 3.5 * Math.max(1, Math.round(d)) / d;
      return { x0: c.x - r, y0: c.y - r, x1: c.x + r, y1: c.y + r };
    }
    var l = z >= ZOOM_CORNICI ? cella : 16 * (tipo === 'png' ? scalaSprite(z) : Math.max(1, Math.round(d))) / d;
    return { x0: c.x - l / 2 + fig.x0 * l, y0: c.y - l / 2 + fig.y0 * l, x1: c.x - l / 2 + (fig.x0 + fig.w) * l, y1: c.y - l / 2 + (fig.y0 + fig.h) * l };
  }
  function sottoIlPuntatore(punto) {
    var z = mappa.getZoom(), q = mappa.containerPointToLatLng(punto), x = Math.floor(q.lng), y = Math.floor(q.lat);
    var r = Math.ceil(24 / (Math.pow(2, z) / 4)) + 3, trovato = null;
    function dentro(b) { return punto.x >= b.x0 && punto.x < b.x1 && punto.y >= b.y0 && punto.y < b.y1; }
    if (accesi.personaggi && mappa.hasLayer(stratoPng)) {
      nelRiquadro(png.blocchi, x - r, y - r, x + r, y + r, pngVisibile).forEach(function (v) {
        if (dentro(riquadroSegno(v.x, v.y, v.fig, z, 'png'))) trovato = { tipo: 'png', v: v };
      });
      if (trovato) return trovato;
    }
    if (mappa.hasLayer(stratoOggetti)) {
      nelRiquadro(blocchiDi(livello), x - r, y - r, x + r, y + r, oggettoAcceso).forEach(function (o) {
        if (dentro(riquadroSegno(o.x, o.y, figuraCarta(o), z, 'ogg'))) trovato = { tipo: 'ogg', o: o };
      });
    }
    return trovato;
  }
  var suggerimento = L.tooltip({ direction: 'top', className: 'suggerimento-segno' }), cursore = null, sotto = null;
  // il bersaglio del gioco (tessera 365) sulla casella: da vicino alla scala della carta, se no a pixel dello schermo
  function mostraCursore(x, y) {
    var z = mappa.getZoom(), d = densita(), pt = z >= ZOOM_CORNICI ? Math.pow(2, z - ZOOM_CORNICI) : Math.max(1, Math.round(d)) / d;
    var f = figuraTessera(TESSERA_CURSORE);
    if (cursore) mappa.removeLayer(cursore);
    cursore = L.marker(ll(x, y), { interactive: false, keyboard: false, zIndexOffset: -1000,
      icon: L.divIcon({ className: 'segno-cursore', iconSize: [16 * pt, 16 * pt], iconAnchor: [8 * pt, 8 * pt],
        html: '<img alt="" src="' + urlTela(f) + '">' }) }).addTo(mappa);
  }
  function nascondiCursore() { if (cursore) { mappa.removeLayer(cursore); cursore = null; } }
  function nascondiSotto() {
    sotto = null;
    nascondiCursore();
    if (mappa.hasLayer(suggerimento)) mappa.removeLayer(suggerimento);
    mappa.getContainer().classList.remove('su-un-segno');
  }
  function mostraSotto(s) {
    var chiave = s ? (s.tipo === 'png' ? 'p' + s.v.p.id : 'o' + s.o.x + ',' + s.o.y + ',' + s.o.o) : null;
    if (chiave === (sotto && sotto.chiave)) return;
    nascondiSotto();
    if (!s) return;
    sotto = { chiave: chiave, s: s };
    var z = mappa.getZoom(), x = s.tipo === 'png' ? s.v.x : s.o.x, y = s.tipo === 'png' ? s.v.y : s.o.y;
    var b = riquadroSegno(x, y, s.tipo === 'png' ? s.v.fig : figuraCarta(s.o), z, s.tipo), c = mappa.latLngToContainerPoint(ll(x, y));
    suggerimento.options.offset = L.point(0, Math.round(b.y0 - c.y));
    suggerimento.setLatLng(ll(x, y)).setContent(esc(s.tipo === 'png' ? s.v.nome : maiuscola(s.o.n)));
    suggerimento.addTo(mappa);
    if (z >= (s.tipo === 'png' ? ZOOM_SPRITE : ZOOM_OGGETTI)) mostraCursore(x, y);
    mappa.getContainer().classList.add('su-un-segno');
  }
  // la scheda di un personaggio o di un oggetto; il personaggio dov'e' all'ora di adesso (non a quella in cui lo si e'
  // trovato: una scheda aperta in ritardo non mescola due ore). Un personaggio su un altro livello non si apre
  function apriScheda(s) {
    var x, y, html;
    if (s.tipo === 'png') {
      var ora = oraCorrente(), pos = oraAttivita(s.v.p, ora);
      if (pos.z !== livello) return;
      x = pos.x; y = pos.y; html = popupPersonaggio(s.v.p, pos, ora);
    } else { x = s.o.x; y = s.o.y; html = popupOggetto(s.o); }
    L.popup().setLatLng(ll(x, y)).setContent(html).openOn(mappa);
  }

  // --- la legenda (il rotolo «Mostra»): la casella, la tessera della voce (a 2x, decisione 7) nella cornice del colore
  // che la carta da' agli oggetti di quella categoria, il nome; i luoghi col pallino, come sulla carta
  function segnoLegenda(k) {
    if (k === 'note') return '<span class="segno-legenda senza-cornice"><span class="rombo-nota"></span></span>';
    if (k === 'disegni') return '<span class="segno-legenda senza-cornice">' + htmlTessera([689], 1) + '</span>';
    if (k === 'luoghi') return '<span class="segno-legenda senza-cornice solo-pallino"><span class="pallino" data-colore="luoghi"></span></span>';
    if (k === 'botteghe') return '<span class="segno-legenda senza-cornice">' + htmlTessera([608], 1) + '</span>';
    if (k === 'porte') return '<span class="segno-legenda senza-cornice"><span class="punta-porta"></span></span>';
    if (k === 'notte') return '<span class="segno-legenda senza-cornice segno-notte">' + htmlTessera([584], 1) + '</span>';
    var cornice = k !== 'personaggi';
    return '<span class="segno-legenda' + (cornice ? '' : ' senza-cornice') + '"' + (cornice ? ' style="--colore:' + (COLORI_CAT[k] || COLORI_CAT.altro) + '"' : '') +
      '>' + htmlTessera(TESSERE_CAT[k] || [623], 1) + '</span>';
  }
  function pannelloStrati() {
    var voci = [['luoghi', 'Luoghi'], ['personaggi', 'Personaggi'], ['botteghe', 'Botteghe']].concat(dati.categorie)
      .concat([['porte', 'Porte e insegne'], ['note', 'Le mie note'], ['disegni', 'I miei disegni'], ['notte', 'Il velo della notte']]);
    el('strati').innerHTML = voci.map(function (v) {
      return '<label class="interruttore"><input type="checkbox" data-strato="' + v[0] + '"' + (accesi[v[0]] ? ' checked' : '') +
        (v[0] === 'botteghe' ? ' aria-describedby="nota-botteghe"' : '') + '>' + segnoLegenda(v[0]) + '<span class="nome-voce">' + esc(v[1]) + '</span></label>' +
        // F6.6: le botteghe, che cosa dice il segno (sotto la voce, a strato acceso)
        (v[0] === 'botteghe' ? '<p id="nota-botteghe" class="nota-grigia opzioni-strato"' + (accesi.botteghe ? '' : ' hidden') + '>All\'ora della carta, ' +
          'aperte con l\'insegna piena e chiuse sotto il retino (da lontano un pallino verde o grigio). Un clic: quando aprono, e il listino.</p>' : '') +
        // onda 4: le porte e le insegne si vedono solo da vicino
        (v[0] === 'porte' ? '<p id="nota-porte" class="nota-grigia opzioni-strato"' + (accesi.porte ? '' : ' hidden') + '>Da vicino: le porte d\'ingresso con la punta d\'oro ' +
          'dal lato della strada, il nome delle botteghe con l\'orario, le stanze che il gioco nomina.</p>' : '') +
        // onda 2: il velo della notte, a che ora e' e che luce fa (anche a velo spento)
        (v[0] === 'notte' ? '<p id="nota-notte" class="nota-grigia opzioni-strato"></p>' : '');
    }).join('');
    el('strati').addEventListener('change', function (e) {
      var k = e.target.dataset.strato;
      if (!k) return;
      accesi[k] = e.target.checked;
      scrivi('accesi', accesi);
      if (k === 'botteghe' || k === 'porte') el('nota-' + k).hidden = !e.target.checked;
      if (k === 'notte') { notte.testo = null; disegnaNotte(); }
      nascondiSotto();
      mostraStrati();
      ridisegnaStrati(false, true);
      rifaiBotteghe();
    });
  }

  // --- ricerca: il prompt del rotolo ---------------------------------------------------------------------------
  // Si scrive dopo il «>» come nel gioco; i risultati prendono il posto delle righe della cronaca finche' si cerca (Esc,
  // o il campo vuoto, le riportano), uno per riga: la tessera del tipo e il nome (decisione 1). La voce migliore sta
  // accanto al prompt, cioe' in fondo; freccia su per entrare nell'elenco. Il brano di un libro o di un cartello si
  // legge solo sulla voce scelta. Il cursore del campo e' l'ankh che gira, alla colonna del cursore
  var indice = [];
  function costruisciIndice() {
    indice = [];
    dati.luoghi.forEach(function (l) { indice.push({ t: l.nome, tipo: 'luogo', lv: l.z, x: l.x, y: l.y, luogo: l }); });
    dati.personaggi.forEach(function (p) {
      indice.push({ t: p.nome || maiuscola(p.tipo), tipo: p.nome ? 'personaggio' : 'creatura', lv: p.z, x: p.x, y: p.y, pers: p });
    });
    indice.forEach(function (v) { v.k = normalizza(v.t); v.kt = v.testo ? normalizza(v.testo) : ''; });
    Object.keys(dati.oggetti).forEach(indiceOggetti);
  }
  // gli oggetti di un livello nell'indice, quando arrivano (caricaOggetti)
  function indiceOggetti(lv) {
    (dati.oggetti[lv] || []).forEach(function (o) {
      if (o.c === 'altro' || o.c === 'uova') return;
      var testo = o.libro !== undefined ? dati.libri[o.libro] : null;
      var v = { t: maiuscola(o.n), tipo: testo ? 'scritta' : 'oggetto', lv: +lv, x: o.x, y: o.y, ogg: o,
        testo: testo ? testo.replace(/[<>&]/g, ' ').replace(/\s+/g, ' ').trim() : null };
      v.k = normalizza(v.t); v.kt = v.testo ? normalizza(v.testo) : '';
      indice.push(v);
    });
  }
  function tesseraRisultato(v) {
    if (v.tipo === 'luogo') return htmlTessera([614], 0.5);
    if (v.pers) return htmlFigura(figuraPng(v.pers), TESSERA_AVATAR, 0.5);
    if (v.tipo === 'scritta') return htmlTessera([691], 0.5);
    return htmlFigura(figuraCarta(v.ogg), 623, 0.5);
  }

  var risultati = [], selezionato = -1, domanda = '';
  function mostraRisultati(si) {
    el('risultati').hidden = !si;
    el('messaggi').hidden = si;
    el('cerca').setAttribute('aria-expanded', String(si));
    if (!si) el('cerca').removeAttribute('aria-activedescendant');
    document.body.classList.toggle('cercando', si);
    misuraRotolo();
    scorriInFondo();
  }
  var annuncioConta = 0;
  // la voce sta sotto il velo acceso (revisione F5.4, difetto 2, con la decisione del 30 settembre)? Il personaggio
  // dove sta all'ora di adesso; gli altri livelli li sa dire il modulo (velata(x, y, z): se non li ha ancora letti
  // risponde velato, li legge e poi annuncia 'dati', che rifa' la ricerca). Un modulo che non sa dire gli altri livelli
  // (senza carica()) e un errore valgono velato: la ricerca non svela mai di piu'
  function sottoIlVelo(v, ora) {
    if (!veloAcceso()) return false;
    var pos = v.pers ? oraAttivita(v.pers, ora) : { x: v.x, y: v.y, z: v.lv };
    try {
      return pos.z === livello || typeof esplorata.velo.carica === 'function' ? !!esplorata.velo.velata(pos.x, pos.y, pos.z) : true;
    } catch (e) { return true; }
  }
  // le voci per la domanda q (gia' normalizzata): prima i nomi (dall'inizio, poi in mezzo), poi i testi di libri e
  // cartelli; al piu' 40, senza quelle sotto il velo
  function trova(q) {
    var ordine = { luogo: 0, personaggio: 1, oggetto: 2, scritta: 2, creatura: 3 }, ora = oraCorrente();
    function punti(v) { var i = v.k.indexOf(q); return i === 0 ? 0 : i > 0 ? 1 : 2; }
    return indice.filter(function (v) { return (v.k.indexOf(q) >= 0 || v.kt.indexOf(q) >= 0) && (!v.ogg || quantiDi(v.ogg) > 0) && !sottoIlVelo(v, ora); })
      .sort(function (a, b) { return punti(a) - punti(b) || ordine[a.tipo] - ordine[b.tipo]; })
      .slice(0, 40);
  }
  function scriviRisultati() {
    var ora = oraCorrente();
    el('risultati').innerHTML = risultati.length ? risultati.map(function (v, i) {
      var lv = v.pers ? oraAttivita(v.pers, ora).z : v.lv;
      return '<li role="option" id="risultato-' + i + '" aria-selected="false" data-i="' + i + '" aria-label="' + esc(v.t + ', ' + v.tipo + ', ' +
        LIVELLI[lv].toLowerCase()) + '" title="' + esc(v.tipo + ', ' + LIVELLI[lv].toLowerCase()) + '">' + tesseraRisultato(v) +
        '<span class="nome-risultato">' + esc(v.t) + '</span></li>';
    }).join('') : '<li class="nessuno" role="option" aria-disabled="true">Nessun risultato.</li>';
  }
  function cerca(q) {
    q = normalizza(q.trim());
    domanda = q;
    // con la ricerca svuotata non restano risultati vecchi che Invio o le frecce potrebbero aprire
    if (q.length < 2) { risultati = []; selezionato = -1; el('risultati').innerHTML = ''; mostraRisultati(false); return; }
    risultati = trova(q);
    selezionato = -1;
    scriviRisultati();
    mostraRisultati(true);
    // quanti risultati, detto una volta sola quando la scrittura si ferma
    var n = ++annuncioConta;
    setTimeout(function () {
      if (n === annuncioConta && !el('risultati').hidden) annuncia(risultati.length ? risultati.length + (risultati.length === 1 ? ' risultato' : ' risultati') + (risultati.length === 40 ? ' o più' : '') : 'Nessun risultato');
    }, 700);
  }
  // la ricerca in corso di nuovo, perche' il velo e' cambiato (acceso, spento, dati nuovi): solo se cambiano le voci, e
  // la voce scelta resta scelta se c'e' ancora
  function rifaiRicerca() {
    if (domanda.length < 2 || !risultati) return;
    var nuove = trova(domanda);
    if (nuove.length === risultati.length && nuove.every(function (v, i) { return v === risultati[i]; })) return;
    var scelta = selezionato >= 0 ? risultati[selezionato] : null, visibili = !el('risultati').hidden;
    risultati = nuove;
    selezionato = -1;
    scriviRisultati();
    if (visibili) {
      misuraRotolo();
      scorriInFondo();
      if (scelta && risultati.indexOf(scelta) >= 0) scegli(risultati.indexOf(scelta));
    }
  }
  // il brano (per le scritte trovate nel testo) sotto la voce scelta, e solo li'
  function branoDi(v) {
    if (!v || !v.kt || v.k.indexOf(domanda) >= 0) return '';
    var j = v.kt.indexOf(domanda);
    return (j > 25 ? '…' : '') + v.testo.slice(Math.max(0, j - 25), j + domanda.length + 35) + '…';
  }
  function scegli(i) {
    var voci = el('risultati').querySelectorAll('li[data-i]');
    selezionato = Math.max(-1, Math.min(voci.length - 1, i));
    voci.forEach(function (v, k) {
      v.setAttribute('aria-selected', String(k === selezionato));
      var b = v.querySelector('.brano');
      if (b) b.remove();
      if (k === selezionato) {
        var testo = branoDi(risultati[k]);
        if (testo) {
          var s = document.createElement('span');
          s.className = 'brano';
          s.textContent = '«' + testo + '»';
          v.appendChild(s);
        }
      }
    });
    if (voci[selezionato]) {
      el('cerca').setAttribute('aria-activedescendant', voci[selezionato].id);
      voci[selezionato].scrollIntoView({ block: 'nearest' });
    } else {
      el('cerca').removeAttribute('aria-activedescendant');
      scorriInFondo();
    }
  }
  function vaiA(v) {
    mostraRisultati(false);
    var ora = oraCorrente();
    var pos = v.pers ? oraAttivita(v.pers, ora) : { x: v.x, y: v.y, z: v.lv };
    // seconda difesa: una voce sotto il velo acceso (un nome nel rotolo, un risultato rimasto da prima) non porta la
    // carta li' e non apre la scheda
    if (sottoIlVelo(v, ora)) {
      rigaComando(maiuscola(v.t) + ': sotto il velo della mappa esplorata.');
      return;
    }
    if (pos.z !== livello) impostaLivello(pos.z, { x: pos.x, y: pos.y, z: 6 });
    else mappa.setView(ll(pos.x, pos.y), Math.max(mappa.getZoom(), 6));
    var html = v.ogg ? popupOggetto(v.ogg) : v.pers ? popupPersonaggio(v.pers, pos, ora) : v.luogo ? popupLuogo(v.luogo) :
      '<h3>' + esc(v.t) + '</h3>' + rigaPosizione(pos.x, pos.y, pos.z);
    L.popup().setLatLng(ll(pos.x, pos.y)).setContent(html).openOn(mappa);
    if (nelCassetto()) { el('cerca').blur(); apriCassetto(false); }
  }
  // l'ankh al posto del cursore del campo: U6 Pergamena ha celle larghe un corpo, quindi la colonna dice la x (col
  // testo leggibile il carattere non e' a celle: l'ankh sta dopo il testo, misurato)
  var misuratore = null;
  function cursoreAnkh() {
    var c = el('cerca'), a = el('cursore-ankh'), etichetta = document.querySelector('.segno-prompt');
    var col = document.activeElement === c && c.selectionEnd != null ? c.selectionEnd : c.value.length, stile = getComputedStyle(c);
    if (!misuratore) { misuratore = document.createElement('canvas').getContext('2d'); }
    misuratore.font = stile.fontSize + ' ' + stile.fontFamily;
    var x = etichetta.offsetWidth + misuratore.measureText(c.value.slice(0, col)).width - c.scrollLeft;
    var larga = parseFloat(stile.fontSize) || 16;
    a.hidden = x > c.offsetLeft + c.offsetWidth - larga / 2;
    a.style.left = Math.round(x / U6.pixel()) * U6.pixel() + 'px';
  }

  // --- note (appunti di tipo "mappa") ---------------------------------------------------------
  var modoNota = false, notaInModifica = null, puntoNota = null, notaDaAprire = null, rigaInAttesa = '';
  // il mirino del gioco (puntatore 1), come il disegno; con la versione (U6.immagine, IMMAGINI di inc/comune.php)
  var MIRINO = 'url("' + U6.immagine('mirino') + '") 8 8, crosshair';
  var aperturaNota = 0;   // cresce a ogni apertura del modulo: una risposta tardiva non tocca il modulo riaperto
  function iconaNota(colore) {
    var gp = U6.pixel(), c = U6.COLORI_NOTE[colore] ? colore : 'oro';
    return L.divIcon(L.extend({ className: 'segno-nota', html: '<span class="rombo-nota" style="--colore:var(--nota-' + c + ')"></span>' }, ancora(9 * gp)));
  }
  function caricaNote() {
    return api('appunti').then(function (r) {
      var tutti = r.appunti || [], tags = {};
      tutti.forEach(function (a) { (a.tag || []).forEach(function (t) { tags[t] = 1; }); });
      U6.riempiTagNoti(el('tag-noti'), Object.keys(tags).sort());
      note = tutti.filter(function (a) { return a.tipo === 'mappa'; });
      disegnaNote();
    });
  }
  function testoTag(n) {
    return n.tag && n.tag.length ? '<p class="tag-elenco">' + n.tag.map(function (t) {
      return '<a class="tag" href="quaderno.php#tag=' + encodeURIComponent(t) + '">#' + esc(t) + '</a>';
    }).join(' ') + '</p>' : '';
  }
  function disegnaNote() {
    stratoNote.clearLayers();
    note.forEach(function (n) {
      if (+n.livello !== livello) return;
      var m = L.marker(ll(+n.x, +n.y), { icon: iconaNota(n.colore), title: n.titolo, zIndexOffset: 600 }).addTo(stratoNote);
      m.bindPopup(function () {
        var div = document.createElement('div');
        div.innerHTML = '<h3>' + esc(n.titolo) + '</h3><div class="testo-nota">' + U6.markdown(n.testo) + '</div>' + testoTag(n) +
          '<div class="azioni-nota"><button type="button" data-a="modifica">Modifica</button>' +
          '<button type="button" data-a="elimina" class="pericolo">Elimina</button>' +
          '<a href="quaderno.php#appunto=' + n.id + '">Nel quaderno</a></div>';
        div.addEventListener('click', function (e) {
          if (e.target.dataset.a === 'modifica') apriModulo(n, null);
          if (e.target.dataset.a === 'elimina' && confirm('Eliminare la nota "' + n.titolo + '"?')) {
            api('appunto_elimina', { id: +n.id }).then(caricaNote);
          }
        });
        return div;
      });
      if (notaDaAprire === +n.id) { notaDaAprire = null; setTimeout(function () { m.openPopup(); }, 300); }
    });
  }
  function erroreNota(testo) { var p = el('errore-nota'); p.textContent = testo; p.hidden = !testo; }
  // riga: la riga del rotolo da scrivere se la nota nuova si salva («Nota- Lat. …»); chiudendo il modulo senza salvare
  // si scrive invece «Nota- annullata.» (critica, difetto 10: prima la riga diceva posata anche una nota annullata)
  function apriModulo(nota, punto, titolo, riga) {
    aperturaNota++;
    notaInModifica = nota; puntoNota = punto; rigaInAttesa = nota ? '' : riga || '';
    var f = el('form-nota');
    el('modulo-titolo').textContent = nota ? 'Modifica la nota' : 'Nuova nota';
    f.titolo.value = nota ? nota.titolo : titolo || '';
    f.testo.value = nota ? nota.testo : '';
    f.tag.value = nota ? U6.tagDelCampo(nota.tag, nota.testo).join(', ') : '';   // gli #hashtag restano nel testo
    f.colore.value = nota ? nota.colore : 'oro';
    erroreNota('');
    el('salva-nota').disabled = false;
    el('modulo-nota').returnValue = '';
    el('modulo-nota').showModal();
  }
  el('form-nota').querySelector('[value="annulla"]').addEventListener('click', function () { el('modulo-nota').close('annulla'); });
  el('modulo-nota').addEventListener('close', function () {
    if (!rigaInAttesa) return;
    if (el('modulo-nota').returnValue !== 'salva') rigaComando('Nota- annullata.');
    rigaInAttesa = '';
  });
  // Salva (anche con Invio in un campo) non chiude il modulo: si chiude solo a salvataggio riuscito,
  // cosi' con un errore del server o del collegamento il testo scritto resta sotto gli occhi
  el('form-nota').addEventListener('submit', function (e) {
    e.preventDefault();
    var modulo = el('modulo-nota'), f = el('form-nota'), pulsante = el('salva-nota');
    var n = notaInModifica, apertura = aperturaNota, riga = rigaInAttesa;
    if (pulsante.disabled) return;
    var corpo = { tipo: 'mappa', titolo: f.titolo.value, testo: f.testo.value, colore: f.colore.value,
      tag: U6.tagConInLinea(f.tag.value, f.testo.value), livello: n ? +n.livello : puntoNota.livello, x: n ? +n.x : puntoNota.x, y: n ? +n.y : puntoNota.y };
    if (n) { corpo.id = +n.id; corpo.rif = n.rif; }
    pulsante.disabled = true;   // niente doppio salvataggio con due Invio
    erroreNota('');
    api('appunto_salva', corpo).then(function (r) {
      if (r.errore) return 'La nota non è stata salvata: ' + r.errore + '.';
      caricaNote();
      if (apertura === aperturaNota) {
        rigaInAttesa = '';
        if (riga) rigaComando(riga);
        modulo.close('salva');
      }
      return '';
    }, function () {
      return 'La nota non è stata salvata: errore di collegamento. Riprovate.';
    }).then(function (errore) {
      if (apertura !== aperturaNota) { if (errore) alert(errore); return; }   // intanto si e' aperta un'altra nota
      pulsante.disabled = false;
      if (!errore) return;
      if (!modulo.open) modulo.showModal();   // chiuso con Esc durante l'attesa: si riapre col testo intatto
      erroreNota(errore);
    });
  });
  // «Nota»: come i comandi del gioco il rotolo chiede «dove?» e si risponde sulla carta; da tastiera (e sul telefono)
  // anche «dove sei» (proposta 8a: la nota sull'Avatar, con data e ora di gioco) e «al centro» della carta. Il fuoco va
  // sulla prima delle due; Esc annulla («Nota- annullata.») e lo riporta su «Nota»
  function modoNotaAcceso(si, esito) {
    if (si && U6.Disegno.aperta()) U6.Disegno.tavolozza(false);
    modoNota = si;
    mappa.getContainer().style.cursor = si ? MIRINO : '';
    el('nuova-nota').setAttribute('aria-pressed', String(si));
    document.body.classList.toggle('modo-nota', si);
    // nel cassetto la carta deve vedersi: si chiude, e sopra il prompt resta la riga «Nota- dove?»
    if (si && nelCassetto() && document.body.classList.contains('pannello-aperto')) apriCassetto(false);
    if (si) {
      var qui = stato && stato.z != null ? '<a href="#" class="parola-chiave" data-nota-qui>dove siete</a> o ' : '';
      var li = rigaComando('Nota- dove? Fate clic sulla carta, o: ', qui + '<a href="#" class="parola-chiave" data-nota-centro>al centro</a>.');
      var primo = li && li.querySelector('a');
      if (primo && (document.activeElement === el('nuova-nota') || nelCassetto())) { fermoRotolo(primo); primo.focus({ preventScroll: true }); }
    } else if (esito) rigaComando(esito);
    aggiornaDidascalia();
    misuraRotolo();
    misuraCassetto();
  }
  el('nuova-nota').addEventListener('click', function () {
    modoNotaAcceso(!modoNota, modoNota ? 'Nota- annullata.' : '');
  });
  function notaQui() {
    if (!stato) return;
    var s = sestante(stato.x, stato.y, stato.z);
    modoNotaAcceso(false);
    apriModulo(null, { x: stato.x, y: stato.y, livello: stato.z }, 'Qui, ' + U6.dataGioco(stato.data, stato.ora) + (s ? ' (' + s + ')' : ''),
      'Nota- dove siete: ' + doveTesto(stato.x, stato.y, stato.z) + '.');
  }
  function notaAlCentro() {
    var c = mappa.getCenter(), x = Math.floor(c.lng), y = Math.floor(c.lat);
    if (!sullaMappa(x, y)) { x = Math.max(0, Math.min(lato(livello) - 1, x)); y = Math.max(0, Math.min(lato(livello) - 1, y)); }
    modoNotaAcceso(false);
    apriModulo(null, { x: x, y: y, livello: livello }, '', 'Nota- ' + doveTesto(x, y, livello) + '.');
  }

  // --- dal vivo: la compagnia, il karma, il cielo; l'Avatar e i compagni sulla carta ---------------------------------
  // Lo stato arriva in due modi: ogni 20 secondi da cielo.js (evento u6:vivo, a pagina visibile) e, con «Dal vivo»
  // acceso, ogni secondo e mezzo da qui (interroga), che guida anche i segnaposto, l'ora dei personaggi e «Segui». Con
  // il gioco spento la vista mostra l'ultimo stato noto, spenta
  var stato = null, attivo = false, eta = null, provviste = null, timerVivo = null, compagniMisurati = -1;
  // l'ultima risposta intera di api.php?azione=vivo (con la scheda della compagnia, F5.6B), per U6.Compagno
  var ultimoVivo = null;
  var stratoVivo = L.layerGroup().addTo(mappa);
  function fascia(k) { return Math.max(0, Math.min(4, Math.floor(k / 20))); }
  function mostraKarma(k) {
    var nota = typeof k === 'number', n = nota ? fascia(k) : -1;
    el('karma').querySelectorAll('span').forEach(function (s) { s.classList.toggle('acceso', +s.dataset.fascia <= n); });
    el('karma').setAttribute('aria-label', nota ? 'Karma: ' + FASCE[n] : 'Karma: non ancora noto');
    el('karma').title = nota ? 'Karma: ' + FASCE[n] : '';
    el('karma-nome').hidden = !nota;
    if (nota) el('karma-nome').innerHTML = '<span class="spento">Karma</span> ' + esc(FASCE[n]);
  }
  function avvelenato(c) {
    var s = c && c.stato;   // dalla F5.5 la maschera di TELEMETRIA.md §5 (1 avvelenato); prima elenco, oggetto o testo
    if (typeof s === 'number') return (s & 1) === 1;
    if (!s) return false;
    if (Array.isArray(s)) return s.some(function (x) { return /velen/i.test(String(x)); });
    if (typeof s === 'object') return !!(s.avvelenato || s.veleno);
    return /velen/i.test(String(s));
  }
  // l'oggetto di un compagno: il campo obj del vivo (F5.5: a cavallo, per esempio) o quello di personaggi.json; per
  // l'Avatar 410. Nella vista della compagnia la sua tessera rivolta in basso; sulla carta la figura intera
  function objMembro(c, i) { var p = perNumero[c.n]; return c.obj || (p && p.o) || (i === 0 ? 410 : null); }
  function tesseraMembro(c, i) {
    var t = tesseraDi(objMembro(c, i));
    return t != null && haTessera(t) ? t : TESSERA_AVATAR;
  }
  function figuraMembro(c, i) { return figuraOggetto(objMembro(c, i)) || figuraTessera(TESSERA_AVATAR); }
  // la vista della compagnia: al piu' cinque righe (primaRiga come row_offset di party_view.cpp), le frecce del font
  // del gioco (glifi 24 e 25) quando ce ne sono altri sopra o sotto, ferme nella colonna di 8 pixel a sinistra degli
  // sprite (party_view.cpp:364-384: comparendo non spostano le righe, e li' un clic non sceglie mai un compagno);
  // anche la rotella le scorre. Il nome nella meta'
  // bassa della riga, la salute %3d in quella alta nei colori del motore (48; avvelenato 0a, sotto 10 0c: sulla
  // pergamena 6d e 04, decisione 9); i segni V (veleno) e ! (salute sotto 10), anche insieme, stanno staccati dal numero
  var primaRiga = 0, htmlCompagnia = null;
  // le righe che la vista mostra: cinque come nel gioco; tre nella colonna compatta quando nemmeno cosi' ci sta tutto
  // (la scala 3x su uno schermo basso, con la tavolozza aperta: adattaColonna)
  function righeCompagnia() { return document.body.classList.contains('compagnia-corta') ? 3 : RIGHE_COMPAGNIA; }
  function disegnaCompagnia() {
    var lista = el('membri'), comp = stato && stato.compagnia || [], n = comp.length, R = righeCompagnia();
    primaRiga = n <= R ? 0 : Math.max(0, Math.min(primaRiga, n - R));
    el('titolo-compagnia').parentNode.classList.toggle('spenta', !attivo);
    el('compagni-su').hidden = primaRiga === 0;
    el('compagni-giu').hidden = primaRiga + R >= n;
    lista.setAttribute('aria-label', n > R ? 'Compagni da ' + (primaRiga + 1) + ' a ' + Math.min(n, primaRiga + R) + ' di ' + n : 'La compagnia');
    var html = comp.slice(primaRiga, primaRiga + R).map(function (c, k) {
      var i = primaRiga + k, pf = +c.pf || 0, veleno = avvelenato(c), critica = pf < 10, salute = veleno ? 'veleno' : critica ? 'critica' : '';
      var segni = (veleno ? 'V' : '') + (critica ? '!' : '');
      var detto = c.nome + ', salute ' + pf + (c.pfmax ? ' su ' + c.pfmax : '') + (veleno ? ', avvelenato' : '') + (critica ? ', in pericolo' : '') +
        (c.liv ? ', livello ' + c.liv : '') + (conScheda() ? ': la scheda della compagnia' : '');
      var dove = c.z != null ? ' · ' + (c.z === livello ? '' : LIVELLI[c.z] + ' · ') + doveTesto(c.x, c.y, c.z) : '';
      return '<li><button type="button" class="membro" data-i="' + i + '"' + (salute ? ' data-salute="' + salute + '"' : '') +
        (conScheda() ? ' aria-haspopup="dialog"' : '') + ' aria-label="' + esc(detto) + '" title="' + esc(detto + dove +
        (conScheda() ? ' (clic sul nome: la scheda; sulla figura: la carta)' : '')) + '">' + htmlTessera([tesseraMembro(c, i)], 1, 'sprite-membro') +
        '<span class="nome-membro" aria-hidden="true">' + esc(c.nome) + '</span>' +
        (segni ? '<span class="segni-membro" aria-hidden="true">' + segni + '</span>' : '') +
        '<span class="salute-membro" aria-hidden="true">' + esc(String(pf).padStart(3, ' ')) + '</span></button></li>';
    }).join('');
    // si riscrive solo se cambia (lo stato arriva ogni secondo e mezzo): il fuoco su un compagno resta
    if (html === htmlCompagnia) return;
    var fuoco = lista.contains(document.activeElement) ? document.activeElement.dataset.i : null;
    lista.innerHTML = html;
    htmlCompagnia = html;
    if (fuoco !== null) { var b = lista.querySelector('.membro[data-i="' + fuoco + '"]') || lista.querySelector('.membro'); if (b) b.focus(); }
  }
  function scorriCompagnia(passi) {
    var n = stato && stato.compagnia ? stato.compagnia.length : 0, prima = primaRiga, R = righeCompagnia();
    primaRiga = Math.max(0, Math.min(Math.max(0, n - R), primaRiga + passi));
    if (primaRiga !== prima) disegnaCompagnia();
    return primaRiga !== prima;
  }
  el('compagni-su').addEventListener('click', function () { scorriCompagnia(-1); if (el('compagni-su').hidden) el('compagni-giu').focus(); });
  el('compagni-giu').addEventListener('click', function () { scorriCompagnia(1); if (el('compagni-giu').hidden) el('compagni-su').focus(); });
  el('righe-compagnia').addEventListener('wheel', function (e) {
    if (e.deltaY && scorriCompagnia(e.deltaY > 0 ? 1 : -1)) e.preventDefault();
  }, { passive: false });
  function testoStato() {
    if (!stato) return ['nessuno stato', 'Nessuno stato del gioco: avviate il gioco con gioca.sh.'];
    if (attivo) return [stato.ora || 'acceso', 'Il gioco è acceso: ' + U6.dataGioco(stato.data, stato.ora)];
    var e = eta == null ? '' : eta < 90 ? eta + ' s' : eta < 5400 ? Math.round(eta / 60) + ' min' : Math.round(eta / 3600) + ' h';
    return ['fermo' + (e ? ' da ' + e : ''), 'Il gioco è fermo' + (e ? ' da ' + e : '') + ': questo è l\'ultimo stato noto.'];
  }
  // quello che i moduli della F5.4 ricevono come «vivo»: i campi di vivo.json e, in piu', la risposta di api.php
  // (stato, attivo, eta, provviste), cosi' vale sia vivo.flag sia vivo.stato.flag
  function vivoModuli() {
    var v = L.extend({}, stato || {});
    v.stato = stato; v.attivo = attivo; v.eta = eta; v.provviste = provviste;
    return v;
  }
  // uno stato di api.php?azione=vivo: la vista della compagnia, il karma, il cielo, i segnaposto, i moduli
  function mostraStato(r) {
    if (!r || r.riprova) return;
    if (r.stato) { stato = r.stato; ultimoVivo = r; if (conScheda()) U6.Compagno.aggiorna(r); }
    if (r.provviste !== undefined) provviste = r.provviste;
    attivo = !!r.attivo; eta = r.eta;
    document.body.classList.toggle('senza-stato', !stato);
    var t = testoStato();
    el('vivo-stato').textContent = t[0];
    el('vivo-stato').title = t[1];
    disegnaCompagnia();
    var quanti = stato && stato.compagnia ? stato.compagnia.length : 0;
    if (quanti !== compagniMisurati) { compagniMisurati = quanti; adattaColonna(); }
    mostraKarma(stato ? stato.karma : null);
    if (stato) { U6.cielo.aggiorna(stato, attivo); velo('vivo', stato); }
    dopoOra();
    aggiornaVivo();
    aggiornaModuli();
    disegnaVicini();
    if (strade) strade.vivo();   // onda 4: la compagnia si e' mossa, la strada si rifa'
    // le botteghe: chi si e' incontrato e i passi della partita si rileggono al piu' una volta al minuto
    if (accesi.botteghe && bott.dati && Date.now() - bott.letta > 60000) caricaBotteghe().then(rifaiBotteghe);
  }
  document.addEventListener('u6:vivo', function (e) { if (!el('vivo').checked) mostraStato(e.detail); });
  // un membro sulla carta: il livello e la vista su di lui (e, nel cassetto, il cassetto chiuso)
  function centraMembro(c) {
    if (!c || c.z == null) return;
    if (c.z !== livello) impostaLivello(c.z, { x: c.x, y: c.y, z: Math.max(mappa.getZoom(), 5) });
    else mappa.setView(ll(c.x, c.y), Math.max(mappa.getZoom(), 5));
    if (nelCassetto()) apriCassetto(false);
  }
  // F5.6B: la scheda della compagnia (U6.Compagno, assets/personaggi.js), se c'e'
  function conScheda() { return modulo('Compagno', 'apri'); }
  // Come nella vista della compagnia del gioco (party_view.cpp:164-168): un clic sul nome (o sulla salute, a destra della
  // figura) apre la vista del personaggio, qui la scheda della compagnia; un clic sulla figura centra la carta su di lui.
  // Da tastiera (Invio, spazio: un clic senza puntatore) la scheda, che ha il suo «Sulla Mappa»
  el('membri').addEventListener('click', function (e) {
    var b = e.target.closest('.membro'), c = b && stato && stato.compagnia && stato.compagnia[+b.dataset.i];
    if (!c) return;
    // la figura e' la tessera a sinistra (16 pixel di gioco): da li' in poi, come x >= 17 nel gioco, e' il nome
    var sulNome = !e.detail || e.clientX - b.getBoundingClientRect().left >= 17 * U6.pixel();
    if (sulNome && conScheda()) {
      // il fuoco torna sul membro anche se intanto la vista della compagnia e' stata riscritta
      var i = b.dataset.i;
      U6.Compagno.apri(c.n, { vivo: ultimoVivo, mappa: centraMembro,
        da: function () { return el('membri').querySelector('.membro[data-i="' + i + '"]') || b; } });
      return;
    }
    centraMembro(c);
  });
  // la misura dei segnaposto dal vivo: da vicino la scala della carta, da lontano un pixel dello schermo intero per
  // pixel della tessera (l'Avatar il doppio). Il contorno e' nell'immagine (tela), quindi resta di pixel interi
  function pixelVivo(z) {
    if (z >= ZOOM_CORNICI) return Math.pow(2, z - ZOOM_CORNICI);
    var d = densita();
    return Math.max(1, Math.round(d)) / d;
  }
  // il segnaposto di una figura: l'immagine col bordo, ancorata al centro della casella (0, 0) della figura
  function iconaVivo(fig, pt, bordo, classe) {
    var w = (16 * fig.w + 2 * bordo) * pt, h = (16 * fig.h + 2 * bordo) * pt;
    return L.divIcon({ className: 'segno-sprite ' + classe, iconSize: [w, h],
      iconAnchor: [(bordo - 16 * fig.x0 + 8) * pt, (bordo - 16 * fig.y0 + 8) * pt], html: '<img alt="" src="' + (/avatar-fermo/.test(classe) ? urlTelaGrigia : urlTela)(fig, bordo) + '">' });
  }
  function popupAvatar() {
    var v = +stato.veicolo || 0;
    return '<h3>' + esc(stato.nome || 'Avatar') + (v ? ', a bordo' : '') + '</h3>' +
      (stato.data ? '<div>' + esc(U6.dataGioco(stato.data, stato.ora)) + (attivo ? '' : ' (l\'ultimo stato noto)') + '</div>' : '') +
      rigaPosizione(stato.x, stato.y, stato.z) +
      '<p><button type="button" class="come-link" data-nota-avatar>Una nota qui</button></p>';
  }
  // I segnaposto dal vivo restano gli stessi da uno stato all'altro (ne arriva uno ogni secondo e mezzo): si spostano
  // e cambiano figura solo quando cambiano, come i luoghi. Ricrearli a ogni stato chiudeva il popup dell'Avatar prima
  // che lo si potesse usare (revisione F5.4, difetto 4). Chiave: 'avatar', o 'c' e il numero d'attore del compagno
  var segniVivo = {};
  function segnoVivo(chiave, x, y, icona, firma, opzioni, titolo) {
    var s = segniVivo[chiave], dove = ll(x, y);
    if (!s) {
      var m = L.marker(dove, L.extend({ icon: icona(), keyboard: false, title: titolo }, opzioni)).addTo(stratoVivo);
      s = segniVivo[chiave] = { m: m, firma: firma, x: x, y: y, titolo: titolo };
      return s;
    }
    if (s.x !== x || s.y !== y) { s.m.setLatLng(dove); s.x = x; s.y = y; }
    if (s.firma !== firma) { s.m.setIcon(icona()); s.firma = firma; }
    if (s.titolo !== titolo) {
      s.titolo = titolo;
      s.m.options.title = titolo;
      if (s.m.getElement()) s.m.getElement().title = titolo;
    }
    return s;
  }
  function togliSegniVivo(tranne) {
    Object.keys(segniVivo).forEach(function (k) {
      if (tranne && tranne[k]) return;
      stratoVivo.removeLayer(segniVivo[k].m);
      delete segniVivo[k];
    });
  }
  // Onda 1, D8: il segno dell'Avatar c'e' sempre che ci sia uno stato, anche con «Dal vivo» spento (la pagina iniziale
  // dice subito «siete qui»), grigio quando il gioco non e' acceso: e' l'ultima posizione nota. I compagni solo dal vivo
  function aggiornaVivo(daCapo) {
    if (daCapo) togliSegniVivo();
    if (!stato) { togliSegniVivo(); return; }
    var z = mappa.getZoom(), pt = pixelVivo(z), veicolo = +stato.veicolo || 0, qui = {}, dalVivo = el('vivo').checked;
    var classeAvatar = 'avatar-vivo' + (attivo ? '' : ' avatar-fermo');
    (stato.compagnia || []).forEach(function (c, i) {
      if (!dalVivo || i === 0 || c.z !== livello) return;
      if (veicolo && c.x === stato.x && c.y === stato.y) return;   // a bordo con l'Avatar
      var k = 'c' + (c.n != null ? c.n : i), fig = figuraMembro(c, i);
      qui[k] = true;
      segnoVivo(k, c.x, c.y, function () { return iconaVivo(fig, pt, 1, 'compagno-vivo'); }, fig.chiave + '@' + pt,
        { interactive: false, zIndexOffset: 900 }, c.nome);
    });
    if (stato.z === livello) {
      // a bordo: la figura del veicolo (la nave e la mongolfiera coi loro pezzi, come map_window.cpp); se no l'Avatar
      var f = (veicolo && figuraOggetto(veicolo)) || figuraMembro((stato.compagnia || [])[0] || { n: 1 }, 0);
      var pa = z >= ZOOM_CORNICI ? pt : 2 * pt;
      qui.avatar = true;
      var s = segnoVivo('avatar', stato.x, stato.y, function () { return iconaVivo(f, pa, 2, classeAvatar); }, f.chiave + '@' + pa + (attivo ? '' : '@fermo'),
        { zIndexOffset: 1000 }, (stato.nome || 'Avatar') + (veicolo ? ', a bordo' : '') + (attivo ? '' : ' (ultima posizione nota)') + ': ' +
        doveTesto(stato.x, stato.y, stato.z));
      if (!s.m.getPopup()) {
        s.m.bindPopup(popupAvatar);
        s.m.on('popupopen', function () { s.popup = popupAvatar(); });
      } else if (s.m.isPopupOpen()) {
        // il popup aperto segue lo stato (la data e la posizione cambiano): si riscrive solo se cambia il testo e se il
        // fuoco non e' dentro (su «copia», su «Una nota qui»)
        var h = popupAvatar(), dentro = s.m.getPopup().getElement();
        if (h !== s.popup && !(dentro && dentro.contains(document.activeElement))) { s.popup = h; s.m.getPopup().setContent(popupAvatar); }
      }
    }
    togliSegniVivo(qui);
  }
  // Onda 1, D4: il giro si ferma a scheda nascosta (riparte quando torna visibile) e a gioco spento chiede ogni 15 s
  // invece che ogni secondo e mezzo; quando il gioco si accende torna al ritmo vivo e lo dice nel rotolo (annuncio)
  var VIVO_ACCESO = 1500, VIVO_SPENTO = 15000, eraAttivo = null;
  function prossimoGiro() {
    clearTimeout(timerVivo);
    timerVivo = null;
    if (!el('vivo').checked || document.hidden) return;
    timerVivo = setTimeout(interroga, attivo ? VIVO_ACCESO : VIVO_SPENTO);
  }
  document.addEventListener('visibilitychange', function () {
    if (!el('vivo').checked) return;
    if (document.hidden) { clearTimeout(timerVivo); timerVivo = null; } else interroga();
  });
  function interroga() {
    clearTimeout(timerVivo);
    timerVivo = null;
    api('vivo').then(function (r) {
      // una risposta arrivata dopo lo spegnimento non riscrive lo stato
      if (!el('vivo').checked) return;
      mostraStato(r);
      if (r && !r.riprova) {
        if (eraAttivo === false && r.attivo) annuncia('Il gioco si è acceso: il viaggio riprende.');
        eraAttivo = !!r.attivo;
      }
      if (r.attivo && el('segui').checked && stato) {
        if (stato.z !== livello) impostaLivello(stato.z, { x: stato.x, y: stato.y, z: Math.max(mappa.getZoom(), 5) });
        else mappa.panTo(ll(stato.x, stato.y), { animate: true });
      }
      if (attesaPng && !(r && r.riprova)) apriPngChiesto();
    }).catch(function () {
      if (el('vivo').checked) el('vivo-stato').textContent = 'il sito non risponde';
      if (attesaPng) apriPngChiesto();
    }).then(prossimoGiro);
  }
  // ?png=N (dai Personaggi e dal Diario): la carta sul personaggio (senza una posizione nell'indirizzo) e la sua
  // scheda. Con «Dal vivo» i personaggi stanno all'ora del gioco, che arriva col primo stato: centratura e scheda
  // aspettano quello (al piu' qualche secondo), invece di usare l'ora del cursore e poi scrivere quella del gioco
  // (revisione F5.4, difetto 5)
  var pngDaAprire = null, pngDaCentrare = false, attesaPng = 0;
  function apriPngChiesto() {
    clearTimeout(attesaPng);
    attesaPng = 0;
    var p = pngDaAprire !== null ? perNumero[pngDaAprire] : null;
    pngDaAprire = null;
    if (!p) return;
    var pos = oraAttivita(p, oraCorrente());
    if (pngDaCentrare) {
      pngDaCentrare = false;
      if (pos.z !== livello) impostaLivello(pos.z, { x: pos.x, y: pos.y, z: 6 });
      else mappa.setView(ll(pos.x, pos.y), Math.max(mappa.getZoom(), 6));
    }
    if (pos.z === livello) setTimeout(function () { apriScheda({ tipo: 'png', v: { p: p } }); }, 300);
  }
  function accendiVivo() {
    scrivi('vivo', el('vivo').checked);
    scrivi('segui', el('segui').checked);
    clearTimeout(timerVivo);
    timerVivo = null;
    if (el('vivo').checked) interroga();
    else api('vivo').then(mostraStato, function () {});
    dopoOra();
    aggiornaDidascalia();
  }

  // --- i moduli della F5.4 nella colonna: «Lune», «Sfera», «Provviste» ----------------------------------------------
  // Ognuno c'e' se c'e' il suo modulo; «Sfera» solo quando la si puo' usare (U6.Sfera.disponibile). Il contenuto del
  // rotolo lo scrive il modulo, e si rifa' solo quando cambia cio' da cui dipende (per non perdere il fuoco dentro)
  var firmeModuli = {}, comandiMisurati = '';
  function aggiornaModuli() {
    var v = vivoModuli(), disponibile = false;
    el('apri-lune').hidden = !modulo('Lune', 'pannello');
    document.body.classList.toggle('con-lune', !el('apri-lune').hidden);
    if (modulo('Sfera', 'griglia') && modulo('Sfera', 'disponibile') && stato) {
      try { disponibile = !!U6.Sfera.disponibile(v); } catch (e) { disponibile = false; }
    }
    el('apri-sfera').hidden = !disponibile;
    if (!disponibile && !el('pannello-sfera').hidden) strumento('pannello-sfera', false);
    el('apri-provviste').hidden = !(modulo('Provviste', 'pannello') && provviste);
    // un comando in piu' o in meno puo' aggiungere o togliere una fila: la colonna si rimisura
    var comandi = [el('apri-lune').hidden, el('apri-sfera').hidden, el('apri-provviste').hidden].join();
    if (comandi !== comandiMisurati) { comandiMisurati = comandi; adattaColonna(); }
    riempiModulo('pannello-lune', 'lune-contenuto', stato ? [stato.data, stato.ora, stato.z] : [], function (c) { U6.Lune.pannello(c, v); });
    riempiModulo('pannello-sfera', 'sfera-contenuto', stato ? [stato.x, stato.y, stato.z, stato.data, stato.ora] : [], function (c) { U6.Sfera.griglia(c, v); });
    // le comodita' nella firma: la dispensa sicura cambia razioni e frasi anche senza toccare l'inventario
    riempiModulo('pannello-provviste', 'provviste-contenuto', [provviste, stato && (stato.compagnia || []).length,
      stato && stato.comodita || null], function (c) { U6.Provviste.pannello(c, provviste, { stato: stato }); });
  }
  function riempiModulo(id, contenuto, firma, riempi, forza) {
    if (el(id).hidden) return;
    var f = JSON.stringify(firma);
    if (!forza && firmeModuli[id] === f) return;
    firmeModuli[id] = f;
    try { riempi(el(contenuto)); } catch (e) {
      el(contenuto).innerHTML = '<p class="nota-grigia">Questo rotolo non si può mostrare adesso.</p>';
      if (window.console) console.warn(id, e);
    }
  }
  // il cielo della colonna, toccato, apre «Lune»
  el('cielo').addEventListener('click', function () { if (!el('apri-lune').hidden) strumento('pannello-lune', true); });
  // «Mostra sulla carta» dai rotoli dei moduli (le mete di Lune e Sfera): la carta va li', col bersaglio del gioco
  document.addEventListener('u6:mostra-luogo', function (e) {
    var d = e.detail || {}, x = Math.floor(+d.x), y = Math.floor(+d.y), z = Math.floor(+d.z) || 0;
    if (!isFinite(x) || !isFinite(y) || z < 0 || z > 5) return;
    e.preventDefault();   // la Mappa lo mostra qui: il modulo non ripiega su index.php#…
    if (z !== livello) impostaLivello(z, { x: x, y: y, z: Math.max(mappa.getZoom(), 5) });
    else mappa.setView(ll(x, y), Math.max(mappa.getZoom(), 5));
    setTimeout(function () { mostraCursore(x, y); }, 350);
    if (d.nome) annuncia('Sulla carta: ' + d.nome + ', ' + doveTesto(x, y, z) + '.');
    if (nelCassetto()) apriCassetto(false);
  });

  // --- il rotolo: le ultime righe della cronaca -----------------------------------------------------------------
  // Dalla partita giocata per ultima: le ultime RIGHE righe (api.php, cronaca_righe), poi ogni 15 secondi a pagina
  // visibile quelle nuove. I nomi dei luoghi e delle persone sono parole chiave (come nel Diario), sottolineate oltre che
  // colorate: un clic li mostra sulla carta; una riga con la posizione porta la carta li'. In coda le righe dei comandi
  // («Nota-»). Le righe si aggiungono in coda senza riscrivere le altre; la riga nuova (e solo lei) si annuncia (#annuncio)
  var rotolo = { partita: null, ultimo: 0, richiesta: 0, prima: true };
  // il rotolo resta «incollato» in fondo (le righe piu' recenti) finche' chi legge non sale: anche quando cambia misura
  var incollato = true;
  // il passo delle righe: l'interlinea dei messaggi; coi risultati l'altezza di una voce (con la scala 1x la mezza
  // tessera, 16 px, e' piu' alta della riga di 10)
  function passoRiga() {
    var v = !el('risultati').hidden && el('risultati').querySelector('li');
    var h = v ? v.getBoundingClientRect().height : 0;
    return h || parseFloat(getComputedStyle(el('messaggi')).lineHeight) || 20;
  }
  function scorriInFondo() { var s = el('scorrimento'); s.scrollTop = s.scrollHeight; incollato = true; }
  function inFondo() { var s = el('scorrimento'); return s.scrollHeight - s.scrollTop - s.clientHeight < 4; }
  // lo scorrimento si ferma su righe intere: niente mezza riga in cima (critica, difetto 4)
  var agganciaTimer = 0;
  el('scorrimento').addEventListener('scroll', function () {
    if (el('risultati').hidden) incollato = inFondo();
    clearTimeout(agganciaTimer);
    agganciaTimer = setTimeout(function () {
      var s = el('scorrimento'), p = passoRiga();
      if (inFondo()) return;
      var t = Math.round(s.scrollTop / p) * p;
      if (Math.abs(t - s.scrollTop) > 0.5) s.scrollTop = t;
    }, 150);
  });
  // l'altezza delle righe: un numero intero di righe (il resto resta sopra, vuoto). Nella colonna e nel cassetto aperto
  // prende quello che avanza; nel cassetto chiuso le righe non ci sono (resta il prompt), i risultati salgono sopra il
  // prompt fino a quattro decimi dello schermo, e col modo nota si vede l'ultima riga («Nota- dove?…»)
  function misuraRotolo() {
    var s = el('scorrimento'), sez = el('rotolo'), p = passoRiga(), chiuso = nelCassetto() && !document.body.classList.contains('pannello-aperto');
    if (!sez.getClientRects().length) return;
    var righe;
    if (chiuso) {
      var ultima = el('messaggi').lastElementChild;
      if (!el('risultati').hidden) righe = Math.max(1, Math.min(Math.ceil(el('risultati').scrollHeight / p - 0.01), Math.floor(0.4 * window.innerHeight / p)));
      else if (modoNota && ultima) righe = Math.max(1, Math.min(4, Math.ceil(ultima.getBoundingClientRect().height / p - 0.01)));
      else righe = 0;
    } else {
      var cs = getComputedStyle(sez), prompt = sez.querySelector('.prompt-cerca'), mp = getComputedStyle(prompt);
      var libero = sez.clientHeight - parseFloat(cs.paddingTop) - parseFloat(cs.paddingBottom) - prompt.offsetHeight -
        parseFloat(mp.marginTop) - parseFloat(mp.marginBottom);
      righe = Math.max(1, Math.floor((libero + 0.5) / p));
    }
    var h = righe * p + 'px';
    if (s.style.height !== h) {
      s.style.height = h;
      if (incollato) scorriInFondo();
    }
  }
  if (window.ResizeObserver) new ResizeObserver(function () { misuraRotolo(); if (incollato && el('risultati').hidden) scorriInFondo(); }).observe(el('rotolo'));
  // Onda 1, D9: senza nessuna partita (nessuno stato, cronaca vuota) il cartiglio «Il primo viaggio» sopra la carta,
  // finche' non lo si chiude (poi non torna, in questo browser); intanto karma e compagnia, vuoti, non si mostrano
  document.body.classList.add('senza-stato');
  function primoViaggio(mostra) {
    var c = el('primo-viaggio');
    if (!c || !mostra || leggi('primo-viaggio-chiuso', false) || typeof U6.primoViaggio !== 'function') return;
    el('primo-viaggio-testo').innerHTML = U6.primoViaggio();
    c.hidden = false;
    el('chiudi-primo-viaggio').addEventListener('click', function () {
      c.hidden = true;
      scrivi('primo-viaggio-chiuso', true);
      mappa.getContainer().focus({ preventScroll: true });
    });
  }
  function annuncia(testo) {
    var a = el('annuncio');
    a.textContent = '';
    setTimeout(function () { a.textContent = testo; }, 50);
  }
  function caricaRotolo() {
    var n = ++rotolo.richiesta, par = rotolo.partita !== null ? { dopo: rotolo.ultimo, ultimi: RIGHE } : { ultimi: RIGHE };
    return api('cronaca_righe', null, par).then(function (r) {
      if (n !== rotolo.richiesta || !r || r.errore) return;
      // un'altra partita (cominciata ora, o la cronaca rifatta): da capo
      if (rotolo.partita !== null && +r.partita !== rotolo.partita) {
        rotolo.partita = null; rotolo.ultimo = 0; rotolo.prima = true;
        return caricaRotolo();
      }
      var ricomincia = rotolo.partita === null;
      rotolo.partita = +r.partita || 0;
      var nuovi = (r.eventi || []).filter(function (e) { return +e.id > rotolo.ultimo; });
      nuovi.forEach(function (e) { rotolo.ultimo = Math.max(rotolo.ultimo, +e.id); });
      aggiungiRighe(nuovi, ricomincia, !rotolo.prima);
      rotolo.prima = false;
    }).catch(function () { /* la cronaca si rilegge al giro dopo */ });
  }
  function rigaComando(testo, htmlCoda) {
    var li = document.createElement('li');
    li.className = 'riga-comando';
    li.innerHTML = esc(testo) + (htmlCoda || '');
    appendiRiga(li);
    annuncia(li.textContent);
    return li;
  }
  // [inizio, fine, attributi] delle parole chiave di una riga: il luogo degli eventi 'luogo' (rif e' il nome inglese),
  // la persona di incontri, compagnia, cadute e livelli (rif e' il numero), il luogo in coda a «Conosci X a Britain.»
  function paroleRiga(e) {
    var t = String(e.testo), voci = [], i;
    var luogo = e.tipo === 'luogo' && e.rif != null ? luoghiEn[e.rif] : null;
    if (luogo && (i = t.indexOf(luogo.nome)) >= 0) voci.push([i, i + luogo.nome.length, 'data-luogo="' + esc(luogo.en) + '"']);
    if (/^(incontro|compagnia|morte|livello_personaggio)$/.test(e.tipo) && /^\d+$/.test(String(e.rif)) && perNumero[+e.rif]) {
      var p = perNumero[+e.rif], nome = p.nome || p.tipo;
      if ((i = t.indexOf(nome)) >= 0) voci.push([i, i + nome.length, 'data-png="' + (+e.rif) + '"']);
    }
    if (e.tipo === 'incontro') {
      dati.luoghi.some(function (l) {
        var coda = ' ' + (l.arrivo || 'a ' + l.nome) + '.', j;
        if (t.slice(-coda.length) !== coda || (j = t.lastIndexOf(l.nome)) < 0) return false;
        voci.push([j, j + l.nome.length, 'data-luogo="' + esc(l.en) + '"']);
        return true;
      });
    }
    return voci.sort(function (a, b) { return a[0] - b[0]; });
  }
  function testoRiga(e) {
    var t = String(e.testo), html = '', da = 0;
    paroleRiga(e).forEach(function (v) {
      if (v[0] < da) return;
      html += esc(t.slice(da, v[0])) + '<a href="#" class="parola-chiave" tabindex="-1" ' + v[2] + '>' + esc(t.slice(v[0], v[1])) + '</a>';
      da = v[1];
    });
    return html + esc(t.slice(da));
  }
  function dateEventoBreve(e) {
    var d = e.gioco ? String(e.gioco).split(' ') : [];
    return U6.dataReale(e.reale) + (d.length === 2 ? ' · in Britannia: ' + U6.dataGioco(d[0], d[1]) : '');
  }
  function rigaEvento(e) {
    var li = document.createElement('li'), dove = e.z !== null && e.z !== undefined && e.x !== null && e.x !== undefined;
    li.dataset.evento = e.id;
    if (dove) {
      li.className = 'su-mappa';
      li.dataset.x = +e.x; li.dataset.y = +e.y; li.dataset.z = +e.z;
      li.tabIndex = -1;
    }
    li.title = dateEventoBreve(e) + (dove ? ' · ' + doveTesto(+e.x, +e.y, +e.z) : '');
    li.innerHTML = testoRiga(e);
    return li;
  }
  // in coda; oltre RIGHE (piu' le righe dei comandi) le piu' vecchie escono. Il fuoco, se era su una riga uscita,
  // passa alla prima rimasta
  function appendiRiga(li) { appendiRighe([li]); }
  // tutte insieme, con una misura sola (scorriInFondo legge scrollHeight)
  function appendiRighe(righe) {
    var lista = el('messaggi'), vuota = lista.querySelector('.vuota');
    if (!righe.length) return;
    if (vuota) vuota.remove();
    var giu = incollato || !lista.children.length, pezzo = document.createDocumentFragment();
    righe.forEach(function (li) { pezzo.appendChild(li); });
    lista.appendChild(pezzo);
    while (lista.children.length > RIGHE + 5) lista.removeChild(lista.firstElementChild);
    fermoRotolo();
    if (giu && el('risultati').hidden) scorriInFondo();
  }
  function aggiungiRighe(nuovi, ricomincia, annunciaNuove) {
    var lista = el('messaggi');
    if (ricomincia) lista.innerHTML = '';
    appendiRighe(nuovi.map(rigaEvento));
    if (!lista.children.length) lista.innerHTML = '<li class="vuota">La cronaca è vuota: comincerà quando giocherete col cronista acceso.</li>';
    if (annunciaNuove && nuovi.length) annuncia(nuovi.map(function (e) { return e.testo; }).join(' '));
    if (ricomincia) scorriInFondo();
  }
  // un solo punto di tabulazione per tutte le righe (critica, difetto 10): le parole chiave e le righe con una
  // posizione hanno tabindex -1, tranne una, 0; le frecce passano dall'una all'altra, Home e Fine vanno in cima e in fondo
  function fermiRotolo() { return Array.prototype.slice.call(el('messaggi').querySelectorAll('a.parola-chiave, li.su-mappa')); }
  function fermoRotolo(scelto) {
    var f = fermiRotolo();
    if (!f.length) return;
    var attuale = scelto && f.indexOf(scelto) >= 0 ? scelto : f.filter(function (x) { return x.tabIndex === 0; })[0];
    if (!attuale || !attuale.isConnected) attuale = f[f.length - 1];
    f.forEach(function (x) { x.tabIndex = x === attuale ? 0 : -1; });
  }
  el('messaggi').addEventListener('keydown', function (e) {
    var f = fermiRotolo(), i = f.indexOf(e.target), j = -1;
    if (i < 0) return;
    if (e.key === 'ArrowUp' || e.key === 'ArrowLeft') j = Math.max(0, i - 1);
    else if (e.key === 'ArrowDown' || e.key === 'ArrowRight') j = Math.min(f.length - 1, i + 1);
    else if (e.key === 'Home') j = 0;
    else if (e.key === 'End') j = f.length - 1;
    else if ((e.key === 'Enter' || e.key === ' ') && e.target.tagName === 'LI') { e.preventDefault(); e.target.click(); return; }
    else if (e.key === 'Escape' && modoNota) { e.preventDefault(); modoNotaAcceso(false, 'Nota- annullata.'); el('nuova-nota').focus(); return; }
    if (j < 0) return;
    e.preventDefault();
    fermoRotolo(f[j]);
    f[j].focus();
  });
  el('messaggi').addEventListener('focusin', function (e) { if (fermiRotolo().indexOf(e.target) >= 0) fermoRotolo(e.target); });
  el('messaggi').addEventListener('click', function (e) {
    var a = e.target.closest('a[data-luogo], a[data-png], a[data-nota-qui], a[data-nota-centro]'), li = e.target.closest('li.su-mappa');
    if (a) {
      e.preventDefault();
      if (a.hasAttribute('data-nota-qui')) { notaQui(); return; }
      if (a.hasAttribute('data-nota-centro')) { notaAlCentro(); return; }
      if (a.dataset.png) {
        var p = perNumero[+a.dataset.png];
        if (p) vaiA({ t: p.nome || p.tipo, pers: p, lv: p.z, x: p.x, y: p.y });
        return;
      }
      var l = luoghiEn[a.dataset.luogo];
      if (l) {
        if (l.z !== livello) impostaLivello(l.z, { x: l.x, y: l.y, z: 5 });
        else mappa.setView(ll(l.x, l.y), Math.max(mappa.getZoom(), 5));
        if (nelCassetto()) apriCassetto(false);
      }
      return;
    }
    if (li) {
      var x = +li.dataset.x, y = +li.dataset.y, z = +li.dataset.z;
      if (z !== livello) impostaLivello(z, { x: x, y: y, z: 6 });
      else mappa.setView(ll(x, y), Math.max(mappa.getZoom(), 6));
      setTimeout(function () { mostraCursore(x, y); }, 350);
      if (nelCassetto()) apriCassetto(false);
    }
  });

  // --- i comandi della colonna: i rotoli accanto («Mostra», «Ora», e quelli dei moduli), «Disegna», la didascalia ---
  var STRUMENTI = { 'pannello-mostra': 'apri-mostra', 'pannello-ora': 'apri-ora', 'pannello-lune': 'apri-lune',
    'pannello-sfera': 'apri-sfera', 'pannello-provviste': 'apri-provviste', 'pannello-vicini': 'apri-vicini',
    'pannello-strada': 'apri-strada' };
  function strumento(id, apri) {
    var p = el(id), b = el(STRUMENTI[id]);
    if (apri === undefined) apri = p.hidden;
    Object.keys(STRUMENTI).forEach(function (k) {
      if (k !== id && !el(k).hidden) { el(k).hidden = true; el(STRUMENTI[k]).setAttribute('aria-expanded', 'false'); }
    });
    p.hidden = !apri;
    b.setAttribute('aria-expanded', String(apri));
    if (apri) {
      if (id === 'pannello-ora') { testoOra(); cieloScelto(); }
      if (id === 'pannello-vicini') { disegnaVicini(true); leggiConosciuti().then(function () { disegnaVicini(); }); }
      else if (id === 'pannello-strada') strade.pannello();
      else if (id !== 'pannello-mostra' && id !== 'pannello-ora') { firmeModuli[id] = null; aggiornaModuli(); }
      var primo = p.querySelector('input:not([disabled]), select, button:not(.chiudi-strumento), a[href]');
      (primo || p.querySelector('.chiudi-strumento')).focus();
      if (nelCassetto()) apriCassetto(false);
    }
    aggiornaDidascalia();
  }
  Object.keys(STRUMENTI).forEach(function (id) {
    el(STRUMENTI[id]).addEventListener('click', function () { strumento(id); });
    el(id).addEventListener('keydown', function (e) {
      if (e.key === 'Escape') { e.preventDefault(); strumento(id, false); el(STRUMENTI[id]).focus(); }
    });
    el(id).querySelector('[data-chiudi]').addEventListener('click', function () { strumento(id, false); el(STRUMENTI[id]).focus(); });
  });
  el('ora-del-gioco').addEventListener('click', function () {
    if (oraDelGioco() === null) return;
    oraScelta = null;
    giornoScelto = null;
    if (!el('vivo').checked) { el('ora').value = String(oraDelGioco()); }
    dopoOra();
    el('ora').focus();
  });
  // «Disegna» apre e chiude la tavolozza (disegno.js); la nota e il disegno non stanno insieme
  el('disegna').addEventListener('click', function () {
    var apri = !U6.Disegno.aperta();
    if (apri && modoNota) modoNotaAcceso(false, 'Nota- annullata.');
    U6.Disegno.tavolozza(apri);
    if (apri && nelCassetto()) apriCassetto(false);
  });
  function dopoTavolozza(s) {
    var b = el('disegna'), prima = b.getAttribute('aria-pressed') === 'true';
    b.setAttribute('aria-pressed', String(s.aperta));
    document.body.classList.toggle('disegnando', s.aperta);
    if (s.aperta && !prima) rigaComando('Disegna- sulla carta.');
    if (!s.aperta && prima) {
      rigaComando('Disegna- fatto.');
      if (el('tavolozza-disegno').contains(document.activeElement)) b.focus();
    }
    aggiornaDidascalia();
    if (s.aperta !== prima) adattaColonna();   // la tavolozza toglie posto al rotolo: il prompt resta in vista
    misuraCassetto();
  }
  // la didascalia sotto i comandi: il nome del comando sotto il puntatore o col fuoco; se no quelli accesi
  var comandoIndicato = null;
  function aggiornaDidascalia() {
    var d = el('didascalia-comandi'), testo;
    if (comandoIndicato) testo = comandoIndicato.dataset.nome;
    else {
      var accesi = Array.prototype.slice.call(document.querySelectorAll('.comando-mappa')).filter(function (c) {
        var i = c.querySelector('input');
        return i ? i.checked : c.getAttribute('aria-pressed') === 'true' || c.getAttribute('aria-expanded') === 'true';
      }).map(function (c) { return c.dataset.nome; });
      testo = accesi.length ? accesi.join(' · ') : '';
    }
    d.textContent = testo;
    d.classList.toggle('indicato', !!comandoIndicato);
  }
  document.querySelector('.comandi-mappa').addEventListener('pointerover', function (e) { comandoIndicato = e.target.closest('.comando-mappa'); aggiornaDidascalia(); });
  document.querySelector('.comandi-mappa').addEventListener('pointerleave', function () { comandoIndicato = null; aggiornaDidascalia(); });
  document.querySelector('.comandi-mappa').addEventListener('focusin', function (e) { comandoIndicato = e.target.closest('.comando-mappa'); aggiornaDidascalia(); });
  document.querySelector('.comandi-mappa').addEventListener('focusout', function () { comandoIndicato = null; aggiornaDidascalia(); });

  // --- il cassetto (sotto circa 1024 px e sui tablet in verticale) -----------------------------------------------
  // chiuso resta il prompt (con i risultati sopra, quando si cerca, e la tavolozza mentre si disegna); --alto-cassetto
  // (l'altezza da chiuso, senza risultati) sposta in alto la carta e cio' che le sta sopra. Aperto copre la carta; un
  // tocco sulla carta lo richiude
  function apriCassetto(si) {
    document.body.classList.toggle('pannello-aperto', si);
    adattaColonna();
    statoPannello();
    misuraCassetto();
    // le righe piu' recenti, come nel gioco; il cassetto, se scorre, dalla cima, ma col prompt in vista
    requestAnimationFrame(function () { misuraRotolo(); scorriInFondo(); if (si) { el('pannello').scrollTop = 0; promptInVista(); } });
  }
  // se la colonna (o il cassetto aperto) scorre e il rotolo col prompt esce sotto la piega, la colonna scende quanto
  // basta a mostrarlo (revisione F5.4, difetti 8 e 9: il prompt non deve restare fuori vista)
  function promptInVista() {
    var c = el('pannello'), r = el('rotolo');
    if (c.scrollHeight <= c.clientHeight + 1 || !r.getClientRects().length) return;
    var fondo = c.getBoundingClientRect().bottom - (parseFloat(getComputedStyle(c).paddingBottom) || 0), giu = r.getBoundingClientRect().bottom - fondo;
    if (giu > 0.5) c.scrollTop += Math.ceil(giu);
  }
  function misuraCassetto() {
    var r = document.documentElement, c = el('pannello');
    if (!nelCassetto()) { r.style.setProperty('--alto-cassetto', '0px'); return; }
    if (document.body.classList.contains('pannello-aperto') || document.body.classList.contains('cercando')) return;
    var h = c.getBoundingClientRect().height + 'px';
    if (r.style.getPropertyValue('--alto-cassetto') !== h) {
      r.style.setProperty('--alto-cassetto', h);
      requestAnimationFrame(function () { mappa.invalidateSize(); marginiPopup(); });
    }
  }
  if (window.ResizeObserver) new ResizeObserver(misuraCassetto).observe(el('pannello'));
  // la colonna compatta: sul computer, con meno di 300 pixel di gioco d'altezza (la scala 3x su uno schermo basso: a
  // 1366x768 sono 222) non entrano cielo, compagnia, comandi e un rotolo che si legga; restano la compagnia e il karma,
  // i comandi e il rotolo (mappa.css). Nel cassetto aperto, lo stesso se tutto insieme non ci sta (un telefono basso,
  // una compagnia di cinque). Se nemmeno compatta ci sta (cinque compagni e la tavolozza aperta, a 3x: revisione F5.4,
  // difetto 9) la compagnia scende a tre righe, con le frecce (compagnia-corta); se ancora non basta la colonna scende
  // fino al prompt (promptInVista). Si misura con la compagnia di cinque righe e col rotolo al suo minimo (le righe
  // misurate prima, piu' alte, sporgerebbero dal rotolo e farebbero scorrere la colonna: all'avvio, con otto compagni,
  // la compagnia restava a tre righe anche dove ne entrano cinque), poi si sceglie e si rimisurano le righe
  function adattaColonna() {
    var b = document.body.classList, c = el('pannello'), aperto = nelCassetto() && b.contains('pannello-aperto');
    el('scorrimento').style.height = '0px';
    if (b.contains('compagnia-corta')) { b.remove('compagnia-corta'); disegnaCompagnia(); }
    // il cassetto a due colonne del tablet (mappa.css) chiede viste, stacco e rotolo affiancati, 136 + 16 + 160 pixel
    // di gioco: alla scala 3x su un tablet in verticale non ci stanno e il rotolo uscirebbe dalla finestra (verifica
    // F5.4). Allora il cassetto resta a una colonna, come sul telefono
    b.toggle('cassetto-stretto', aperto && (136 + 16 + 160) * U6.pixel() > c.clientWidth);
    if (!nelCassetto()) b.toggle('colonna-compatta', (window.innerHeight - c.getBoundingClientRect().top) / U6.pixel() < 300);
    else {
      b.remove('colonna-compatta');
      if (aperto && nonCiSta()) b.add('colonna-compatta');
    }
    if (b.contains('colonna-compatta') && (aperto || !nelCassetto()) && nonCiSta()) { b.add('compagnia-corta'); disegnaCompagnia(); }
    misuraRotolo();
    promptInVista();
  }
  // la colonna scorre, o al rotolo restano meno di tre righe
  function nonCiSta() {
    var c = el('pannello'), r = el('rotolo'), cs = getComputedStyle(r);
    if (!r.getClientRects().length) return false;
    var libero = r.clientHeight - parseFloat(cs.paddingTop) - parseFloat(cs.paddingBottom) - r.querySelector('.prompt-cerca').offsetHeight;
    return c.scrollHeight > c.clientHeight + 1 || (nelCassetto() && libero < 3 * passoRiga());
  }

  // --- strati dalla cronaca (F5.2): «Calore» e «La via percorsa»; «Mappa esplorata» (F5.4) -------------------------
  // Tutti e due dalla partita giocata per ultima (PROGETTO_F5.md 3.7; azioni calore, tracce e cronaca di api.php,
  // che senza le tabelle nuove del cronista danno liste vuote), o da quella scelta negli Annali: il collegamento
  // «Aprite il calore sulla Mappa» porta ?calore=<metrica>&partita=<n> (0: tutte le partite, la carriera; li' la via
  // resta quella della partita piu' recente, perche' una via e' di una sessione).
  // Il calore e' un'immagine con un pixel per zona di 8x8 caselle (la maglia dei chunk della mappa originale), posata
  // sulla carta con i limiti del livello e ingrandita a pixel netti; il colore e' un gradino di una rampa della
  // tavolozza, in scala logaritmica (la presenza va da dieci secondi a ore). L'opacita' e' una velatura a retino come
  // il riempimento dei disegni (mappa.css): un pixel di gioco su quattro, due su quattro, tre o tutti, perche' una
  // trasparenza vera mescolerebbe i colori fuori dalla tavolozza.
  // La via e' la linea della sessione scelta (un punto ogni 10 secondi di gioco attivo e a ogni cambio di livello),
  // spezzata dove il cronista segna un salto (caricamento, portale, teletrasporto) e dove due punti vicini sono
  // troppo lontani per essere un tragitto (un caricamento non riconosciuto): una linea li' sarebbe falsa.
  // Sopra, i segni degli eventi del diario di quella sessione, con la tessera del loro tipo come nel Diario.
  // dal poco al molto: piu' tempo o piu' cadute, piu' intenso, cioe' piu' chiaro e caldo come una fiamma che si
  // ravviva (ambra: dal bruno al giallo; fuoco: dal rosso scuro al giallo; mare: dal blu alla schiuma). Le mappe di
  // calore degli Annali (grafici.js) devono usare le stesse rampe nello stesso verso: vi porta «Aprite il calore»
  var RAMPE = {
    ambra: ['#962800', '#be5500', '#eb9200', '#ffba00', '#ffd324', '#ffe749'],   // 3c 3a 38 37 35 33
    fuoco: ['#690000', '#df0000', '#ff4100', '#ff7d00', '#ffbe00', '#ffdf00'],   // 2d 27 e2 e4 e6 e7: nero, rosso, arancio, giallo
    mare: ['#0071ff', '#4196ff', '#7dbeff', '#badfff', '#dbefff', '#ffffff']      // 77 75 73 71 70 0f: dal blu alla schiuma
  };
  // le quattro metriche della tabella calore: rampa, nome nel riquadro delle coordinate, misura di un valore,
  // cosa dire quando sul livello non c'e' niente, e che cosa conta (la riga sotto la tendina)
  var METRICHE_CALORE = {
    presenza: { rampa: 'ambra', nome: 'presenza', misura: durata, vuoto: 'nessuna presenza registrata',
      conta: 'Il tempo passato in ogni zona.' },
    cadute: { rampa: 'fuoco', nome: '', misura: function (v) { return v + (v === 1 ? ' caduta' : ' cadute'); }, vuoto: 'nessuna caduta registrata',
      conta: 'Le cadute dell\'Avatar e dei compagni.' },
    mare: { rampa: 'mare', nome: 'per mare', misura: durata, vuoto: 'nessun viaggio per mare registrato',
      conta: 'Il tempo in nave, in scialuppa o sulla zattera.' },
    cielo: { rampa: 'mare', nome: 'in mongolfiera', misura: durata, vuoto: 'nessun volo registrato',
      conta: 'Il tempo in volo sulla mongolfiera.' }
  };
  var VELATURE = ['un quarto', 'metà', 'tre quarti', 'piena'];   // i valori 1-4 del cursore dell'opacita'
  // la via: il colore del mezzo (0e 0b 0d, col contorno 00), i veicoli del cronista (VEICOLI: nave, scialuppa,
  // zattera, mongolfiera; un altro mezzo, come il cavallo, resta «a piedi»)
  var COLORI_VIA = { piedi: '#ffff55', mare: '#55ffff', cielo: '#ff55ff' };
  var VEICOLI_MARE = { 412: 1, 414: 1, 415: 1 }, VEICOLI_CIELO = { 423: 1 };
  var SALTO_FALSO = 128;   // caselle fra due punti vicini oltre le quali non c'e' un tragitto da tracciare
  // gli eventi del diario: il nome del tipo e la tessera, come TIPI di diario.js; il traguardo, che nel Diario e' il
  // sigillo d'oro (piu' grande di una mezza tessera), qui e' l'ankh del gioco (592), il glifo gargoyle la pergamena
  var TIPI_EVENTO = {
    sessione: ['Sessione', 890], luogo: ['Luogo', 614], livello: ['Profondità', 630], incontro: ['Incontro', 402],
    compagnia: ['Compagnia', 384], livello_personaggio: ['Crescita', 527], karma: ['Karma', 872], oggetto: ['Oggetto', 623],
    quest: ['Missione', 691], traguardo: ['Traguardo', 592], morte: ['Caduta', 892], finale: ['Finale', 570],
    veicolo: ['Viaggio', 688], viaggio: ['Portale', 605], gargoyle: ['Lingue', 691], partita: ['Partita', 409],
    record: ['Record', 527], schermata: ['Schermata', 678],
    reazione: ['Voci', 403]  // F6.2: come in diario.js, il mondo si accorge di te
  };

  var rendererVia = L.svg({ pane: 'via', padding: 0.5 });
  var stratoVia = L.layerGroup();
  var calore = { richiesta: 0, strato: null, celle: null, massimo: 0, z: -1, metrica: '', partita: -1, titolo: '' };
  var via = { richiesta: 0, partita: 0, scelta: 0, nome: '', sessione: null, sessioni: [], punti: [],
    eventi: {}, ultimoEvento: 0, eventiDi: 0 };

  function durata(s) {
    var m = Math.round(s / 60);
    if (s < 60) return s + ' s';
    if (m < 60) return m + ' min';
    return Math.floor(m / 60) + ' h ' + String(m % 60).padStart(2, '0') + ' min';
  }
  function scriviStato(id, testo) { if (el(id).textContent !== testo) el(id).textContent = testo; }

  // La partita degli strati: quella scelta negli Annali (fissa: il suo numero, 0 = tutte le partite) o, senza
  // scelta, la giocata per ultima. Da' { id, titolo, via: { id, nome } }, dove 'via' e' la partita della via (per
  // tutte le partite la piu' recente), oppure null se la cronaca non ha partite. Si chiede una volta e poi di nuovo a
  // ogni rinnovo (rinnova), perche' intanto se ne puo' essere cominciata un'altra. Una partita degli Annali che la
  // cronaca non ha (una cronaca rifatta, un numero sbagliato) si lascia, lo si dice, e si torna alla piu' recente;
  // una partita unita in un'altra si legge in quella viva (api.php, cronaca_sintesi)
  var fissa = null, promessaPartita = null;
  function partitaStrati(rinnova) {
    if (rinnova || !promessaPartita) {
      var chiesta = fissa;
      var p = promessaPartita = api('cronaca_sintesi', null, chiesta ? { partita: chiesta } : null).then(function (r) {
        if (r.errore) throw new Error(r.errore);
        var partite = r.partite || [], id = +r.partita;
        var nome = function (n) {
          var d = partite.filter(function (x) { return +x.id === n; })[0];
          // il numero distingue due partite dello stesso Avatar, come nel Diario e negli Annali
          return d ? d.avatar + ' · n. ' + d.id : '';
        };
        // intanto si e' tornati alla piu' recente (strati-annali-recente): questa risposta non vale piu'
        if (chiesta !== fissa) return partitaStrati(promessaPartita === p);
        if (chiesta && !nome(id)) {
          sceltaAnnali(null);
          avvisoAnnali('La partita scelta negli Annali non è nella cronaca' + (partite.length ? ': gli strati mostrano la più recente.' : '.'), false);
          return partitaStrati(true);
        }
        if (!partite.length) return null;
        var recente = { id: +partite[0].id, nome: nome(+partite[0].id) };
        if (chiesta === 0) {
          avvisoAnnali('Scelta negli Annali: tutte le partite. La via resta quella della più recente.', true);
          return { id: 0, titolo: 'Tutte le partite', via: recente };
        }
        if (chiesta) avvisoAnnali('Scelta negli Annali: la partita di ' + nome(id) + '.', true);
        return { id: id, titolo: 'Partita di ' + nome(id), via: { id: id, nome: nome(id) } };
      });
      p.catch(function () { if (promessaPartita === p) promessaPartita = null; });   // l'errore non resta in memoria
    }
    return promessaPartita;
  }
  // la scelta degli Annali sta nella voce della cronologia (history.state, che scriviHash conserva): ricaricando la
  // pagina resta, ma l'indirizzo non la porta. null: la partita piu' recente
  function sceltaAnnali(n) {
    var prima = fissa;
    fissa = n;
    history.replaceState(n === null ? null : { partita: n }, '', location.href);
    if (n !== prima) velo('partita', n);
  }
  // la riga sopra gli strati che dice da dove viene la partita, col pulsante per tornare alla piu' recente ('' la
  // toglie)
  function avvisoAnnali(testo, conPulsante) {
    scriviStato('strati-annali-testo', testo);
    el('strati-annali-recente').hidden = !conPulsante;
    el('strati-annali').hidden = !testo;
  }

  // --- «Calore»
  function passoCalore(v, massimo, passi) {
    if (massimo <= 1) return passi - 1;
    return Math.max(0, Math.min(passi - 1, Math.floor(Math.log(Math.max(1, v)) / Math.log(massimo) * passi)));
  }
  function caricaCalore() {
    var n = ++calore.richiesta, z = livello, metrica = el('calore-metrica').value;
    if (!accesi.calore) { disegnaCalore(); return; }
    // un altro livello o un'altra metrica: via subito l'immagine di prima, che qui direbbe il falso
    if (calore.z !== z || calore.metrica !== metrica) {
      calore.celle = null;
      disegnaCalore();
      scriviStato('calore-stato', 'Un momento…');
    }
    partitaStrati().then(function (p) {
      if (n !== calore.richiesta) return null;
      if (!p) {
        calore.celle = null;
        disegnaCalore();
        scriviStato('calore-stato', 'Nella cronaca non c\'è ancora nessuna partita.');
        return null;
      }
      // un'altra partita (cominciata intanto, o scelta o lasciata negli Annali): come sopra
      if (calore.partita !== p.id) {
        calore.celle = null;
        disegnaCalore();
        scriviStato('calore-stato', 'Un momento…');
      }
      return api('calore', null, { partita: p.id, z: z, metrica: metrica }).then(function (r) {
        if (n !== calore.richiesta) return;
        if (r.errore) throw new Error(r.errore);
        var celle = {};
        (r.celle || []).forEach(function (c) { celle[c[0] + ',' + c[1]] = +c[2]; });
        calore.celle = celle; calore.massimo = +r.massimo || 0; calore.z = z; calore.metrica = metrica;
        calore.partita = p.id; calore.titolo = p.titolo;
        disegnaCalore();
      });
    }).catch(function () {
      if (n === calore.richiesta) scriviStato('calore-stato', 'La cronaca non si legge in questo momento: riprovo fra un minuto.');
    });
  }
  function disegnaCalore() {
    var celle = accesi.calore && calore.z === livello ? calore.celle : null, chiavi = celle ? Object.keys(celle) : [];
    if (!chiavi.length) {
      if (calore.strato && mappa.hasLayer(calore.strato)) mappa.removeLayer(calore.strato);
      if (celle) scriviStato('calore-stato', calore.titolo + ', ' + LIVELLI[livello] + ': ' + METRICHE_CALORE[calore.metrica].vuoto + '.');
      return;
    }
    var m = METRICHE_CALORE[calore.metrica], rampa = RAMPE[m.rampa], n = lato(livello) / 8;
    var tela = document.createElement('canvas'), ctx;
    tela.width = tela.height = n;
    ctx = tela.getContext('2d');
    chiavi.forEach(function (k) {
      var c = k.split(','), cx = +c[0], cy = +c[1];
      if (cx < 0 || cy < 0 || cx >= n || cy >= n) return;
      ctx.fillStyle = rampa[passoCalore(celle[k], calore.massimo, rampa.length)];
      ctx.fillRect(cx, cy, 1, 1);
    });
    var url = tela.toDataURL('image/png');
    if (!calore.strato) {
      calore.strato = L.imageOverlay(url, estensione(livello), { pane: 'calore', className: 'calore-immagine', interactive: false });
    } else {
      calore.strato.setUrl(url).setBounds(estensione(livello));
    }
    if (!mappa.hasLayer(calore.strato)) calore.strato.addTo(mappa);
    velaturaCalore();
    scriviStato('calore-stato', calore.titolo + ', ' + LIVELLI[livello] + ': ' + chiavi.length +
      (chiavi.length === 1 ? ' zona' : ' zone') + ' di 8×8 caselle, al massimo ' + m.misura(calore.massimo) + ' in una.');
  }
  function velaturaCalore() {
    var v = +el('calore-velatura').value, testo = VELATURE[v - 1] || '';
    el('calore-velatura').setAttribute('aria-valuetext', testo);
    el('calore-velatura-testo').textContent = testo;
    if (calore.strato && calore.strato.getElement()) calore.strato.getElement().setAttribute('data-velatura', String(v));
  }
  function rampaCalore() {
    var m = METRICHE_CALORE[el('calore-metrica').value], rampa = RAMPE[m.rampa];
    el('calore-conta').textContent = m.conta;
    el('calore-rampa').innerHTML = rampa.map(function () { return '<span></span>'; }).join('');
    el('calore-rampa').querySelectorAll('span').forEach(function (s, i) { s.style.setProperty('--colore', rampa[i]); });
  }
  // il valore della zona sotto il puntatore, per il riquadro delle coordinate
  function caloreQui(x, y) {
    if (!accesi.calore || !calore.celle || calore.z !== livello) return '';
    var v = calore.celle[Math.floor(x / 8) + ',' + Math.floor(y / 8)], m = METRICHE_CALORE[calore.metrica];
    return v ? ' · ' + (m.nome ? m.nome + ' ' : '') + m.misura(v) : '';
  }

  // --- «La via percorsa»
  function tipoVia(veicolo) { return VEICOLI_MARE[veicolo] ? 'mare' : VEICOLI_CIELO[veicolo] ? 'cielo' : 'piedi'; }
  function secondi(iso) { var t = Date.parse(iso); return isNaN(t) ? null : t; }
  function dateEvento(reale, gioco) {
    var d = gioco ? String(gioco).split(' ') : [];
    return U6.dataReale(reale) + (d.length === 2 ? ' · in Britannia: ' + U6.dataGioco(d[0], d[1]) : '');
  }
  // gli eventi della partita con un luogo (il cronista li scrive con x, y, z), presi a pezzi e poi solo i nuovi
  // (onda 2: li leggono la via e i traguardi appuntati; una lettura in corso vale per tutti e due)
  var eventiInCorso = null;
  function caricaEventi(partita) {
    if (via.eventiDi !== partita) { via.eventi = {}; via.ultimoEvento = 0; via.eventiDi = partita; eventiInCorso = null; }
    if (eventiInCorso) return eventiInCorso;
    function prendi() {
      return api('cronaca', null, { partita: partita, dopo: via.ultimoEvento, limite: 5000 }).then(function (r) {
        if (r.errore || via.eventiDi !== partita) return null;
        (r.eventi || []).forEach(function (e) {
          via.ultimoEvento = Math.max(via.ultimoEvento, +e.id);
          if (e.x !== null && e.y !== null && e.z !== null && e.x !== undefined) via.eventi[e.id] = e;
        });
        return r.altri ? prendi() : null;
      });
    }
    var p = eventiInCorso = prendi();
    p.then(function () { if (eventiInCorso === p) eventiInCorso = null; }, function () { if (eventiInCorso === p) eventiInCorso = null; });
    return p;
  }
  function caricaVia() {
    var n = ++via.richiesta;
    if (!accesi.via) { disegnaVia(); return; }
    if (!via.punti.length) scriviStato('via-stato', 'Un momento…');
    partitaStrati().then(function (s) {
      if (n !== via.richiesta) return null;
      var p = s && s.via;
      if (!p) {
        via.partita = 0; via.sessione = null; via.sessioni = []; via.punti = [];
        riempiSessioni();
        disegnaVia();
        scriviStato('via-stato', 'Nella cronaca non c\'è ancora nessuna partita.');
        return null;
      }
      // un'altra partita: di nuovo l'ultima sessione, e via subito la linea di prima, che qui direbbe il falso
      if (via.partita !== p.id) {
        via.partita = p.id; via.scelta = 0; via.sessione = null; via.sessioni = []; via.punti = [];
        riempiSessioni();
        disegnaVia();
        scriviStato('via-stato', 'Un momento…');
      }
      var par = { partita: p.id };
      if (via.scelta) par.sessione = via.scelta;
      // gli eventi sono un di piu': se non arrivano la via si disegna lo stesso
      return Promise.all([api('tracce', null, par), caricaEventi(p.id).catch(function () { return null; })]).then(function (r) {
        if (n !== via.richiesta) return;
        if (r[0].errore) throw new Error(r[0].errore);
        via.nome = p.nome;
        via.sessione = r[0].sessione;
        via.sessioni = r[0].sessioni || [];
        via.punti = r[0].punti || [];
        riempiSessioni();
        disegnaVia();
      });
    }).catch(function () {
      if (n === via.richiesta) scriviStato('via-stato', 'La cronaca non si legge in questo momento: riprovo fra un minuto.');
    });
  }
  function riempiSessioni() {
    var s = el('via-sessione'), lista = via.sessioni.slice();
    if (via.sessione && !lista.some(function (x) { return +x.id === +via.sessione; })) lista.push({ id: via.sessione, inizio: '' });
    s.disabled = !lista.length;
    s.innerHTML = lista.length ? lista.map(function (x) {
      return '<option value="' + (+x.id) + '"' + (+x.id === +via.sessione ? ' selected' : '') + '>' +
        esc(x.inizio ? U6.dataReale(x.inizio) : 'sessione ' + x.id) + '</option>';
    }).join('') : '<option value="">nessuna</option>';
  }
  // l'intervallo di tempo della sessione: dal suo inizio all'inizio della sessione dopo (per l'ultima, fino a oggi);
  // senza l'elenco, dal primo all'ultimo punto
  function finestraSessione() {
    var ini = null, fine = null;
    via.sessioni.forEach(function (x) { if (+x.id === +via.sessione) ini = secondi(x.inizio); });
    if (ini !== null) {
      via.sessioni.forEach(function (x) { var t = secondi(x.inizio); if (t !== null && t > ini && (fine === null || t < fine)) fine = t; });
    } else if (via.punti.length) {
      ini = secondi(via.punti[0][5]);
      fine = secondi(via.punti[via.punti.length - 1][5]);
      if (fine !== null) fine += 1000;
    }
    return [ini, fine];
  }
  // la misura dei segni sulla mappa: il lato in px CSS e il punto d'ancora arrotondato al pixel dello schermo, cosi'
  // il disegno a pixel del segno non cade a mezzo pixel
  function ancora(latoSegno) {
    var ps = 1 / densita(), meta = Math.round(latoSegno / 2 / ps) * ps;
    return { iconSize: [latoSegno, latoSegno], iconAnchor: [meta, meta] };
  }
  function latoSegnoEvento() {
    var prova = document.createElement('div');
    prova.className = 'segno-via segno-evento-via';
    prova.style.cssText = 'position:absolute;visibility:hidden';
    prova.innerHTML = U6.tesseraHtml(614, 0.5);
    document.body.appendChild(prova);
    var l = prova.getBoundingClientRect().width;
    document.body.removeChild(prova);
    return l;
  }
  function segnoEvento(tipo) { return U6.tesseraHtml(TIPI_EVENTO[tipo] ? TIPI_EVENTO[tipo][1] : 691, 0.5); }
  function disegnaVia() {
    stratoVia.clearLayers();
    if (!accesi.via) {
      if (mappa.hasLayer(stratoVia)) mappa.removeLayer(stratoVia);
      el('via-centra').hidden = true;
      return;
    }
    if (!mappa.hasLayer(stratoVia)) stratoVia.addTo(mappa);
    var gp = U6.pixel(), punti = via.punti, tratti = [], riprese = [], corrente = null, prec = null, qui = 0;
    // i tratti del livello mostrato, [x, y, z, veicolo, salto, reale, gioco]: uno nuovo dopo un salto, dopo un altro
    // livello e quando cambia il mezzo (allora dal punto prima, cosi' la linea resta continua)
    punti.forEach(function (p, i) {
      var salto = i > 0 && (+p[4] === 1 || (prec[2] === p[2] &&
        Math.max(Math.abs(p[0] - prec[0]), Math.abs(p[1] - prec[1])) > SALTO_FALSO));
      var tipo = tipoVia(+p[3]);
      if (p[2] !== livello) corrente = null;
      else {
        qui++;
        if (salto) riprese.push(p);
        if (!corrente || salto) { corrente = { tipo: tipo, punti: [ll(p[0], p[1])] }; tratti.push(corrente); }
        else if (tipo !== corrente.tipo) { corrente = { tipo: tipo, punti: [ll(prec[0], prec[1]), ll(p[0], p[1])] }; tratti.push(corrente); }
        else corrente.punti.push(ll(p[0], p[1]));
      }
      prec = p;
    });
    // prima tutti i contorni neri e poi i colori: dove la via si incrocia non si interrompe
    [[4, null], [2, true]].forEach(function (passata) {
      tratti.forEach(function (t) {
        if (t.punti.length < 2) return;
        L.polyline(t.punti, { renderer: rendererVia, interactive: false, className: 'via-tratto', opacity: 1,
          color: passata[1] ? COLORI_VIA[t.tipo] : CONTORNO, weight: passata[0] * gp, lineCap: 'round', lineJoin: 'round' }).addTo(stratoVia);
      });
    });
    // i pallini: inizio, riprese, ultimo punto
    var segnoPallino = ancora(7 * gp), ultima = via.sessioni.length && +via.sessioni[0].id === +via.sessione;
    function segnoPunto(p, colore, titolo) {
      L.marker(ll(p[0], p[1]), { title: titolo, zIndexOffset: 500,
        icon: L.divIcon(L.extend({ className: 'segno-via segno-pallino', html: '<span class="pallino" data-colore="' + colore + '" aria-hidden="true"></span>' }, segnoPallino)) })
        .bindPopup('<h3>' + esc(titolo) + '</h3><p><small>' + esc(dateEvento(p[5], p[6])) + '</small></p>')
        .addTo(stratoVia);
    }
    var primo = punti[0], ultimo = punti[punti.length - 1];
    if (primo && primo[2] === livello) segnoPunto(primo, 'inizio', 'Inizio della sessione');
    riprese.forEach(function (p) { segnoPunto(p, 'ripresa', 'Ripresa dopo un caricamento o un portale'); });
    if (ultimo && ultimo !== primo && ultimo[2] === livello) segnoPunto(ultimo, 'fine', ultima ? 'Ultimo punto, per ora' : 'Fine della sessione');
    // gli eventi del diario nella finestra della sessione, uno per casella (piu' eventi nello stesso punto: un segno
    // solo, col primo, e tutti nel popup), sotto i pallini; l'inizio e la fine della sessione li dicono gia' i pallini
    var f = finestraSessione(), caselle = {}, nEventi = 0, segno = null;
    Object.keys(via.eventi).map(function (k) { return via.eventi[k]; })
      .sort(function (a, b) { return a.id - b.id; })
      .forEach(function (e) {
        var t = secondi(e.reale);
        // i traguardi, col loro strato acceso, li appunta quello (onda 2): qui sarebbero due volte
        if (e.tipo === 'sessione' || (e.tipo === 'traguardo' && accesi.traguardi) || +e.z !== livello || f[0] === null || t === null || t < f[0] || (f[1] !== null && t >= f[1])) return;
        (caselle[e.x + ',' + e.y] = caselle[e.x + ',' + e.y] || []).push(e);
        nEventi++;
      });
    Object.keys(caselle).forEach(function (k) {
      var lista = caselle[k], e = lista[0];
      segno = segno || ancora(latoSegnoEvento());
      L.marker(ll(+e.x, +e.y), { title: lista.length > 1 ? lista.length + ' eventi: ' + e.testo : e.testo, riseOnHover: true,
        icon: L.divIcon(L.extend({ className: 'segno-via segno-evento-via', html: segnoEvento(e.tipo) }, segno)) })
        .bindPopup(function () {
          return lista.map(function (x) {
            return '<h3>' + esc(TIPI_EVENTO[x.tipo] ? TIPI_EVENTO[x.tipo][0] : U6.maiuscola(x.tipo)) + '</h3><p>' + esc(x.testo) +
              '<br><small>' + esc(dateEvento(x.reale, x.gioco)) + '</small></p>';
          }).join('');
        })
        .addTo(stratoVia);
    });
    // lo stato, e il pulsante per vedere tutta la via
    el('via-centra').hidden = !punti.length;
    if (!via.partita) return;
    if (!punti.length) {
      scriviStato('via-stato', via.sessioni.length ? 'Questa sessione non ha ancora una via: il cronista ne segna un punto ogni 10 secondi di gioco.' :
        'Partita di ' + via.nome + ': nessuna sessione con una via, per ora.');
    } else if (!qui) {
      var livelli = [];
      punti.forEach(function (p) { if (livelli.indexOf(p[2]) < 0) livelli.push(p[2]); });
      scriviStato('via-stato', (ultima ? 'L\'ultima sessione' : 'La sessione') + ' di ' + via.nome + ' non passa da questo livello (è su: ' +
        livelli.map(function (z) { return LIVELLI[z] || 'livello ' + z; }).join('; ') + ').');
    } else {
      scriviStato('via-stato', (ultima ? 'L\'ultima sessione' : 'La sessione') + ' di ' + via.nome + ', su questo livello: ' +
        qui + (qui === 1 ? ' punto' : ' punti') +
        (riprese.length ? ', ' + riprese.length + (riprese.length === 1 ? ' ripresa' : ' riprese') : '') +
        (nEventi ? ', ' + nEventi + (nEventi === 1 ? ' evento' : ' eventi') + ' del diario' : '') + '.');
    }
  }
  // tutta la via nella vista: quella del livello mostrato o, se qui non passa, quella del livello dell'ultimo punto.
  // Lo zoom si calcola qui (a zoom z una casella e' 2^z / 4 px) e non con fitBounds, perche' cambiando livello
  // impostaLivello avvia lo zoom animato sul livello intero, che alla fine vincerebbe su un fitBounds dato subito dopo
  function centraVia() {
    var punti = via.punti, lv = livello, qui;
    if (!punti.length) return;
    qui = punti.filter(function (p) { return p[2] === lv; });
    if (!qui.length) {
      lv = punti[punti.length - 1][2];
      qui = punti.filter(function (p) { return p[2] === lv; });
    }
    inquadraPunti(lv, qui);
  }
  // le caselle date (del livello lv) nella vista, o nella parte che un rotolo non copre: per la via e per «Come ci arrivo»
  function inquadraPunti(lv, qui, coperto) {
    var x0 = Infinity, y0 = Infinity, x1 = -Infinity, y1 = -Infinity, dim = mappa.getSize(), margine = 80;
    qui.forEach(function (p) { x0 = Math.min(x0, p[0]); y0 = Math.min(y0, p[1]); x1 = Math.max(x1, p[0]); y1 = Math.max(y1, p[1]); });
    coperto = coperto || { destra: 0, sotto: 0 };
    var scala = Math.min(Math.max(dim.x - margine - coperto.destra, 1) / (x1 - x0 + 1), Math.max(dim.y - margine - coperto.sotto, 1) / (y1 - y0 + 1));
    var z = Math.max(lv === 0 ? 1 : 3, Math.min(6, Math.floor(Math.log(4 * scala) / Math.LN2)));
    var cella = Math.pow(2, z) / 4;
    var vista = { x: Math.floor((x0 + x1) / 2 + coperto.destra / 2 / cella), y: Math.floor((y0 + y1) / 2 + coperto.sotto / 2 / cella), z: z };
    if (lv !== livello) impostaLivello(lv, vista);
    else mappa.setView(ll(vista.x, vista.y), z);
  }

  // --- «Traguardi sbloccati» (onda 2) ------------------------------------------------------------------------------
  // I traguardi della partita degli strati appuntati dove li si e' sbloccati: gli eventi 'traguardo' del diario (il
  // cronista li scrive con x, y, z; rif e' l'id del traguardo), gli stessi che legge la via (caricaEventi). Il segno e'
  // l'ankh del gioco su un cartellino d'oro, come gli eventi della via; piu' traguardi nella stessa casella, un segno
  // solo e tutti nel popup. Il popup porta alla carta nella sala dei Traguardi (traguardi.php#t=) e alla riga del
  // Diario (diario.php#evento=). Sono traguardi gia' sbloccati: lo spoiler non ha niente da nascondere
  var stratoTraguardi = L.layerGroup(), trag = { richiesta: 0, partita: 0, nome: '' };
  function caricaTraguardi() {
    var n = ++trag.richiesta;
    if (!accesi.traguardi) { disegnaTraguardi(); return; }
    partitaStrati().then(function (s) {
      if (n !== trag.richiesta) return null;
      var p = s && s.via;
      if (!p) {
        trag.partita = 0;
        disegnaTraguardi();
        scriviStato('traguardi-stato', 'Nella cronaca non c\'è ancora nessuna partita.');
        return null;
      }
      return caricaEventi(p.id).then(function () {
        if (n !== trag.richiesta) return;
        trag.partita = p.id;
        trag.nome = p.nome;
        disegnaTraguardi();
      });
    }).catch(function () {
      if (n === trag.richiesta) scriviStato('traguardi-stato', 'La cronaca non si legge in questo momento: riprovo fra un minuto.');
    });
  }
  function popupTraguardi(lista) {
    return lista.map(function (e) {
      var titolo = String(e.testo || '').replace(/^Traguardo sbloccato: /, '').replace(/\.$/, ''), id = e.rif != null && /^[A-Za-z0-9_.:-]+$/.test(String(e.rif)) ? String(e.rif) : null;
      return '<h3><span class="sigillo-ankh" aria-hidden="true"></span> ' + esc(titolo) + '</h3><p><small>' + esc(dateEvento(e.reale, e.gioco)) + '</small><br>' +
        (id ? '<a href="traguardi.php#t=' + encodeURIComponent(id) + '">Nella sala dei traguardi</a> · ' : '') +
        '<a href="diario.php#evento=' + (+e.id) + '">Nel diario</a></p>';
    }).join('') + rigaPosizione(+lista[0].x, +lista[0].y, +lista[0].z);
  }
  function disegnaTraguardi() {
    stratoTraguardi.clearLayers();
    if (!accesi.traguardi) {
      if (mappa.hasLayer(stratoTraguardi)) mappa.removeLayer(stratoTraguardi);
      return;
    }
    if (!mappa.hasLayer(stratoTraguardi)) stratoTraguardi.addTo(mappa);
    if (!trag.partita || via.eventiDi !== trag.partita) return;
    var tutti = Object.keys(via.eventi).map(function (k) { return via.eventi[k]; })
      .filter(function (e) { return e.tipo === 'traguardo'; }).sort(function (a, b) { return a.id - b.id; });
    var caselle = {}, qui = 0, altrove = {}, segno = null;
    tutti.forEach(function (e) {
      if (+e.z !== livello) { altrove[+e.z] = (altrove[+e.z] || 0) + 1; return; }
      (caselle[e.x + ',' + e.y] = caselle[e.x + ',' + e.y] || []).push(e);
      qui++;
    });
    Object.keys(caselle).forEach(function (k) {
      var lista = caselle[k], e = lista[0], titolo = String(e.testo || '').replace(/^Traguardo sbloccato: /, '').replace(/\.$/, '');
      segno = segno || ancora(latoSegnoEvento());
      L.marker(ll(+e.x, +e.y), { title: (lista.length > 1 ? lista.length + ' traguardi: ' : 'Traguardo: ') + titolo, riseOnHover: true, zIndexOffset: 400,
        icon: L.divIcon(L.extend({ className: 'segno-via segno-evento-via segno-traguardo', html: U6.tesseraHtml(592, 0.5) }, segno)) })
        .bindPopup(function () { return popupTraguardi(lista); })
        .addTo(stratoTraguardi);
    });
    var su = Object.keys(altrove).map(function (z) { return (LIVELLI[z] || 'livello ' + z) + ' ' + altrove[z]; });
    scriviStato('traguardi-stato', !tutti.length ? 'Partita di ' + trag.nome + ': nessun traguardo sbloccato in un punto della carta, per ora.' :
      'Partita di ' + trag.nome + ': ' + (qui ? qui + (qui === 1 ? ' traguardo' : ' traguardi') + ' su questo livello' : 'nessun traguardo su questo livello') +
      (su.length ? ' (altrove: ' + su.join('; ') + ')' : '') + '.');
  }

  // --- «Mappa esplorata» (proposta 4, U6.Esplorata, assets/esplorata.js): le zone mai attraversate velate di
  // pergamena, livello per livello. Lo strato lo fa il modulo, una volta sola; la Mappa lo mette e lo toglie dalla carta
  // e gli dice il livello, la partita degli strati e lo stato dal vivo. Lo spoiler (decisione del 30 settembre, che
  // sostituisce il contratto F5.4): con «Nessuno» il velo e' sempre acceso; con «Prudente» (di serie) e con «Tutto» c'e'
  // in «Mostra», parte spento e si accende a scelta, che il browser ricorda (accesi.esplorata). Col velo acceso sotto il
  // velo pieno non si disegnano luoghi, personaggi e oggetti (velato()), e la ricerca non trova cio' che vi sta sotto,
  // su qualunque livello (sottoIlVelo()); col velo spento si vede e si trova tutto
  var esplorata = { velo: null };
  function veloObbligato() {
    if (modulo('Esplorata', 'obbligato')) {
      try { return !!U6.Esplorata.obbligato(U6.spoiler()); } catch (e) { /* come sotto */ }
    }
    return U6.spoiler() === 0;
  }
  function veloDaAccendere() {
    if (modulo('Esplorata', 'acceso')) {
      try { return !!U6.Esplorata.acceso(U6.spoiler(), !!accesi.esplorata); } catch (e) { /* come sotto */ }
    }
    return veloObbligato() || !!accesi.esplorata;
  }
  function veloAcceso() { return !!(esplorata.velo && mappa.hasLayer(esplorata.velo)); }
  function avviaEsplorata() {
    if (!modulo('Esplorata', 'strato')) return;
    try {
      esplorata.velo = U6.Esplorata.strato(L, mappa, { livello: livello, z: livello, partita: function () { return fissa; },
        pane: 'esplorata', zIndex: 385 }) || null;
    } catch (e) {
      esplorata.velo = null;
      if (window.console) console.warn('mappa esplorata', e);
    }
    if (!esplorata.velo) return;
    if (typeof esplorata.velo.on === 'function') {
      // la riga di stato sempre; luoghi, personaggi e oggetti solo se la carta coperta e' cambiata col velo sulla carta
      // (il modulo lo dice con 'carta'): col velo spento non c'e' niente da rifare (revisione F5.4, difetto 1: ogni zona
      // nuova dal vivo rifaceva tutte le tessere)
      esplorata.velo.on('cambio', function (e) {
        statoEsplorata();
        if (veloAcceso() && (!e || e.carta !== false)) dopoVelo();
      });
      // cio' che il velo copre su un livello qualunque e' cambiato: la ricerca aperta si rifa'
      esplorata.velo.on('dati', function () { rifaiRicerca(); if (strade) strade.velo(); });
    }
    el('voce-esplorata').hidden = false;
    el('strato-esplorata').addEventListener('change', function () {
      accesi.esplorata = this.checked;
      scrivi('accesi', accesi);
      aggiornaEsplorata();
    });
    document.addEventListener('u6:spoiler', aggiornaEsplorata);
    aggiornaEsplorata();
  }
  // chiama un metodo del velo, se c'e' (livello, partita, vivo)
  function velo(metodo) {
    var v = esplorata.velo, args = Array.prototype.slice.call(arguments, 1);
    if (v && typeof v[metodo] === 'function') {
      try { v[metodo].apply(v, args); } catch (e) { if (window.console) console.warn('mappa esplorata', metodo, e); }
    }
  }
  // la riga sotto l'interruttore: che cosa si vede (info() del modulo)
  function statoEsplorata() {
    var v = esplorata.velo, testo = 'Velo spento: si vede tutta la carta.';
    if (v && mappa.hasLayer(v)) {
      try { testo = (v.info && v.info().testo) || ''; } catch (e) { testo = ''; }
    }
    scriviStato('esplorata-stato', testo);
  }
  function perVelo() {
    if (modulo('Esplorata', 'perche')) {
      try { var t = U6.Esplorata.perche(U6.spoiler()); if (t) return String(t); } catch (e) { /* come sotto */ }
    }
    var s = U6.spoiler(), cosa = 'copre le zone mai attraversate, e la ricerca non trova ciò che vi sta sotto.';
    return s === 0 ? 'Con lo spoiler «Nessuno» il velo resta acceso: ' + cosa :
      'Con lo spoiler «' + (s === 1 ? 'Prudente' : 'Tutto') + '» il velo si accende a scelta (di serie è spento, e questo ' +
      'browser ricorda la scelta). Acceso, ' + cosa;
  }
  // il velo sulla carta o no, secondo lo spoiler e la scelta; luoghi, personaggi, oggetti e ricerca si rifanno solo se
  // e' cambiato (messo sulla carta, o tolto: tolto il modulo non annuncia niente)
  function aggiornaEsplorata() {
    var v = esplorata.velo;
    if (!v) return;
    var obbligato = veloObbligato(), acceso = veloDaAccendere(), casella = el('strato-esplorata'), prima = mappa.hasLayer(v);
    casella.checked = acceso;
    casella.disabled = obbligato;
    scriviStato('esplorata-perche-testo', perVelo());
    if (acceso && !prima) v.addTo(mappa);
    if (!acceso && prima) mappa.removeLayer(v);
    statoEsplorata();
    if (acceso !== prima) { dopoVelo(); rifaiRicerca(); }
  }

  function metricaValida(m) { return typeof m === 'string' && Object.prototype.hasOwnProperty.call(METRICHE_CALORE, m); }
  // Il collegamento degli Annali, «Aprite il calore sulla Mappa»: index.php?calore=<metrica>&partita=<n>#<lv>/4/<x>/<y>
  // (la zona piu' calda). Accende lo strato Calore con quella metrica, come se li' si fosse scelto a mano (quindi
  // ricordato), e fa guardare agli strati quella partita (0: tutte). Poi i due parametri escono dall'indirizzo:
  // ricaricando la pagina, o da un segnalibro, non si riaccende uno strato spento a mano; la partita resta nella voce
  // della cronologia (sceltaAnnali) finche' non si torna alla piu' recente. Da' la metrica, o null
  function leggiAnnali() {
    var cerca = new URLSearchParams(location.search), metrica = cerca.get('calore'), partita = cerca.get('partita');
    var n = history.state && typeof history.state.partita === 'number' ? history.state.partita : null;
    if (metrica !== null || partita !== null) {
      cerca.delete('calore');
      cerca.delete('partita');
      var resto = cerca.toString();
      history.replaceState(null, '', location.pathname + (resto ? '?' + resto : '') + location.hash);
      n = partita !== null && /^\d{1,9}$/.test(partita) ? +partita : null;
    }
    if (n !== null) sceltaAnnali(n);
    if (!metricaValida(metrica)) return null;
    accesi.calore = true;
    scrivi('accesi', accesi);
    scrivi('calore.metrica', metrica);
    return metrica;
  }

  // i comandi del rotolo «Mostra»: gli interruttori (nello stesso 'accesi' degli altri strati), la metrica e la
  // velatura del calore (ricordate; la metrica puo' arrivare dagli Annali), la sessione della via (di serie l'ultima: 0)
  // e il ritorno dalla partita degli Annali alla piu' recente
  function pannelloCronaca(metricaAnnali) {
    var metrica = metricaAnnali || leggi('calore.metrica', 'presenza'), velo = +leggi('calore.velatura', 2);
    el('calore-metrica').value = metricaValida(metrica) ? metrica : 'presenza';
    el('calore-velatura').value = String(velo >= 1 && velo <= 4 ? velo : 2);
    rampaCalore();
    velaturaCalore();
    [['calore', caricaCalore], ['via', caricaVia], ['traguardi', caricaTraguardi]].forEach(function (s) {
      var casella = el('strato-' + s[0]), opzioni = el('opzioni-' + s[0]) || el(s[0] + '-stato');
      casella.checked = !!accesi[s[0]];
      opzioni.hidden = !casella.checked;
      casella.addEventListener('change', function () {
        accesi[s[0]] = casella.checked;
        scrivi('accesi', accesi);
        opzioni.hidden = !casella.checked;
        if (casella.checked) partitaStrati(true);
        s[1]();
      });
    });
    // il fuoco, che col pulsante nascosto andrebbe perso, passa al primo strato
    el('strati-annali-recente').addEventListener('click', function () {
      sceltaAnnali(null);
      avvisoAnnali('', false);
      el('strato-calore').focus();
      partitaStrati(true);
      caricaCalore();
      caricaVia();
      caricaTraguardi();
    });
    el('calore-metrica').addEventListener('change', function () {
      scrivi('calore.metrica', this.value);
      rampaCalore();
      caricaCalore();
    });
    el('calore-velatura').addEventListener('input', function () {
      scrivi('calore.velatura', +this.value);
      velaturaCalore();
    });
    el('via-sessione').addEventListener('change', function () {
      via.scelta = via.sessioni.length && +this.value === +via.sessioni[0].id ? 0 : +this.value;
      caricaVia();
    });
    el('via-centra').addEventListener('click', centraVia);
    // la scala dei pixel cambia lo spessore della via e la misura dei segni
    document.addEventListener('u6:preferenze', function () { if (accesi.via) disegnaVia(); });
    // ogni minuto, a pagina visibile, di nuovo dalla cronaca: la partita puo' essere cambiata, la via dell'ultima
    // sessione allungata
    setInterval(function () {
      if (document.hidden || (!accesi.calore && !accesi.via && !accesi.traguardi)) return;
      partitaStrati(true);
      if (accesi.calore) caricaCalore();
      if (accesi.via) caricaVia();
      if (accesi.traguardi) caricaTraguardi();
    }, 60000);
  }


  // --- avvio e interazione ---------------------------------------------------------------
  function leggiHash() {
    // il centro puo' stare nel bordo concesso da setMaxBounds, quindi x e y anche negativi; livelli 0-5
    var m = /^#([0-5])\/(\d)\/(-?\d+)\/(-?\d+)$/.exec(location.hash);
    return m ? { lv: +m[1], z: +m[2], x: +m[3], y: +m[4] } : null;
  }
  function scriviHash() {
    var c = mappa.getCenter();
    // history.state tiene la partita scelta negli Annali (sceltaAnnali): resta
    history.replaceState(history.state, '', '#' + livello + '/' + mappa.getZoom() + '/' + Math.floor(c.lng) + '/' + Math.floor(c.lat));
  }

  // Leaflet da' il fuoco alla mappa a ogni pressione del puntatore, e al primo clic della pagina Chromium lo conta come
  // fuoco da tastiera (:focus-visible): con fuoco-puntatore il contorno del fuoco (mappa.css) resta spento finche' la
  // mappa si usa col puntatore, e torna coi tasti
  (function () {
    var c = mappa.getContainer(), dalPuntatore = false;
    c.addEventListener('pointerdown', function () { dalPuntatore = true; setTimeout(function () { dalPuntatore = false; }, 0); }, true);
    c.addEventListener('focus', function () { c.classList.toggle('fuoco-puntatore', dalPuntatore); });
    c.addEventListener('keydown', function (e) { if (e.target === c) c.classList.remove('fuoco-puntatore'); });
  }());

  // lo zoom cambia la misura dei segni dal vivo (da vicino seguono la carta)
  var zoomPrima = null;
  mappa.on('zoomstart', nascondiSotto);
  mappa.on('zoomend', function () {
    var z = mappa.getZoom();
    mostraStrati();
    rifaiBotteghe();
    if (zoomPrima === null || pixelVivo(z) !== pixelVivo(zoomPrima) || (z >= ZOOM_CORNICI) !== (zoomPrima >= ZOOM_CORNICI)) aggiornaVivo();
    zoomPrima = z;
  });
  mappa.on('popupopen', function (e) {
    var x = e.popup.getElement() && e.popup.getElement().querySelector('.leaflet-popup-close-button');
    if (x) { x.setAttribute('aria-label', 'Chiudi'); x.title = 'Chiudi'; }
    nascondiSotto();
  });
  mappa.on('moveend', scriviHash);
  // copia negli appunti le coordinate della sfera di cristallo (il pulsante dei popup, il riquadro delle coordinate).
  // Il riscontro si vede (il pulsante dice «copiato», il riquadro «Copiato: 4S 0W» per un secondo e mezzo) e si sente
  // (#annuncio, fuori dalla colonna: vale anche a colonna chiusa; revisione F5.4, difetto 10)
  var riquadroTimer = 0;
  function copiaSfera(testo, pulsante) {
    var riscontro = function (detto) {
      annuncia(detto);
      if (pulsante && pulsante !== el('coordinate')) {
        var prima = pulsante.textContent;
        pulsante.textContent = 'copiato';
        setTimeout(function () { pulsante.textContent = prima; }, 1500);
      } else if (pulsante) {
        var c = el('coordinate');
        clearTimeout(riquadroTimer);
        if (!c.hasAttribute('data-riscontro')) c.setAttribute('data-prima', c.innerHTML);
        c.setAttribute('data-riscontro', '');
        c.textContent = detto;
        riquadroTimer = setTimeout(rimettiRiquadro, 1500);
      }
    };
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(testo).then(function () { riscontro('Copiato: ' + testo); },
        function () { riscontro('Non si può copiare: ' + testo); });
    } else riscontro('Da copiare: ' + testo);
  }
  // il riquadro torna a dire le coordinate di prima (se nel frattempo il puntatore non le ha gia' cambiate)
  function rimettiRiquadro() {
    var c = el('coordinate');
    clearTimeout(riquadroTimer);
    if (!c.hasAttribute('data-riscontro')) return;
    c.innerHTML = c.getAttribute('data-prima') || '';
    c.removeAttribute('data-riscontro');
    c.removeAttribute('data-prima');
  }
  mappa.getContainer().addEventListener('click', function (e) {
    var b = e.target.closest('.copia-sfera');
    if (b) { e.preventDefault(); copiaSfera(b.dataset.sfera, b); return; }
    if (e.target.closest('[data-nota-avatar]')) { e.preventDefault(); mappa.closePopup(); notaQui(); }
  });
  // le coordinate come il sestante, e le caselle; col calore acceso anche il valore della zona sotto il puntatore: il
  // colore non e' l'unica informazione. Un clic sul riquadro copia quelle della sfera di cristallo (proposta 7)
  var ultimoPunto = null;
  mappa.on('mousemove', function (e) {
    var x = Math.floor(e.latlng.lng), y = Math.floor(e.latlng.lat), su = sullaMappa(x, y), s = su ? sestante(x, y, livello) : null;
    ultimoPunto = su ? { x: x, y: y, z: livello } : null;
    var sf = su ? coordinateSfera(x, y, livello) : null;
    clearTimeout(riquadroTimer);
    el('coordinate').removeAttribute('data-riscontro');
    el('coordinate').removeAttribute('data-prima');
    el('coordinate').innerHTML = !su ? esc(LIVELLI[livello]) + ' · fuori dalla mappa' :
      (s ? esc(s) : esc(LIVELLI[livello])) + ' <span class="caselle">· ' + x + ', ' + y + '</span>' + esc(caloreQui(x, y));
    el('coordinate').title = sf ? 'Fate clic per copiare le coordinate da scrivere nella sfera di cristallo: ' + sf : '';
    el('coordinate').classList.toggle('copiabile', !!sf);
    if (!modoNota && !(U6.Disegno.strumento && U6.Disegno.strumento())) mostraSotto(sottoIlPuntatore(e.containerPoint));
  });
  el('coordinate').addEventListener('click', function () {
    var p = ultimoPunto, sf = p ? coordinateSfera(p.x, p.y, p.z) : null;
    if (sf) copiaSfera(sf, el('coordinate'));
  });
  mappa.getContainer().addEventListener('mouseleave', nascondiSotto);
  mappa.on('click', function (e) {
    if (!modoNota) {
      if (U6.Disegno.strumento && U6.Disegno.strumento()) return;
      var s = sottoIlPuntatore(e.containerPoint);
      if (s) { apriScheda(s); return; }
      if (nelCassetto() && document.body.classList.contains('pannello-aperto')) apriCassetto(false);
      return;
    }
    var x = Math.floor(e.latlng.lng), y = Math.floor(e.latlng.lat);
    if (!sullaMappa(x, y)) return;   // clic nel bordo scuro: si resta in modo nota
    modoNotaAcceso(false);
    // il livello si fissa col punto: 'Segui l'Avatar' puo' cambiarlo mentre il modulo e' aperto
    apriModulo(null, { x: x, y: y, livello: livello }, '', 'Nota- ' + doveTesto(x, y, livello) + '.');
  });
  el('livello').addEventListener('change', function () { impostaLivello(+this.value); });
  // spostare il cursore stacca l'ora da quella del gioco (decisione 10): «L'ora del gioco» la riattacca
  el('ora').addEventListener('input', function () { oraScelta = +this.value; dopoOra(); });

  // il prompt: la ricerca, le frecce (su entra nell'elenco, verso la voce meno buona; giu' torna verso il prompt),
  // Invio, Esc; l'ankh segue il cursore
  var cercaCampo = el('cerca');
  cercaCampo.addEventListener('input', function () { cerca(this.value); cursoreAnkh(); });
  // gli oggetti degli altri livelli servono alla ricerca: si chiedono appena si entra nel campo (D17)
  cercaCampo.addEventListener('focus', caricaTuttiGliOggetti);
  cercaCampo.addEventListener('input', caricaTuttiGliOggetti);   // anche senza il fuoco (valori scritti da script)
  cercaCampo.addEventListener('keydown', function (e) {
    var voci = el('risultati').querySelectorAll('li[data-i]');
    if (e.key === 'ArrowDown' || e.key === 'ArrowUp') {
      e.preventDefault();
      if (voci.length && el('risultati').hidden) mostraRisultati(true);   // dopo Esc le frecce riaprono l'elenco
      if (voci.length) scegli(selezionato + (e.key === 'ArrowUp' ? 1 : -1));
    } else if (e.key === 'Enter' && risultati.length && !el('risultati').hidden) {
      // Invio apre solo una voce dell'elenco che si vede (dopo Esc o dopo vaiA l'elenco e' nascosto)
      e.preventDefault();
      vaiA(risultati[Math.max(selezionato, 0)]);
    } else if (e.key === 'Escape') {
      if (!el('risultati').hidden) mostraRisultati(false);
      else if (this.value) { this.value = ''; cerca(''); }
      else this.blur();
    }
  });
  ['keyup', 'click', 'focus', 'blur', 'select', 'scroll'].forEach(function (t) { cercaCampo.addEventListener(t, cursoreAnkh); });
  cercaCampo.addEventListener('focus', function () { if (this.value.trim().length >= 2 && risultati.length) mostraRisultati(true); });
  el('risultati').addEventListener('click', function (e) {
    var li = e.target.closest('li[data-i]');
    if (li) vaiA(risultati[+li.dataset.i]);
  });
  // tasti della pagina: «/» porta al prompt (apre le viste se sono chiuse), Esc chiude il modo nota
  document.addEventListener('keydown', function (e) {
    var t = e.target, inCampo = t.closest && t.closest('input, textarea, select, [contenteditable], dialog');
    if (e.key === '/' && !inCampo && !e.ctrlKey && !e.metaKey && !e.altKey) {
      e.preventDefault();
      if (document.body.classList.contains('pannello-chiuso') && !nelCassetto()) el('apri-pannello').click();
      cercaCampo.focus();
    } else if (e.key === 'Escape' && modoNota && !inCampo) {
      modoNotaAcceso(false, 'Nota- annullata.');
      el('nuova-nota').focus();
    }
  });

  // il pannello (la colonna): sul computer aperto di serie (pannello-chiuso lo toglie), nel cassetto chiuso
  // (pannello-aperto lo apre); aria-expanded del pulsante segue quello che si vede, anche passando da una misura all'altra
  function statoPannello() {
    var b = document.body.classList;
    el('apri-pannello').setAttribute('aria-expanded', String(nelCassetto() ? b.contains('pannello-aperto') : !b.contains('pannello-chiuso')));
  }
  el('apri-pannello').addEventListener('click', function () {
    if (nelCassetto()) apriCassetto(!document.body.classList.contains('pannello-aperto'));
    else document.body.classList.toggle('pannello-chiuso');
    // la tavolozza del disegno sta nella colonna: con la colonna chiusa si chiude anche lei
    if (!nelCassetto() && document.body.classList.contains('pannello-chiuso') && U6.Disegno.aperta()) U6.Disegno.tavolozza(false);
    statoPannello();
    setTimeout(function () { mappa.invalidateSize(); marginiPopup(); misuraRotolo(); }, 50);
  });
  if (cassetto.addEventListener) {
    cassetto.addEventListener('change', function () {
      if (!nelCassetto()) document.body.classList.remove('pannello-aperto');
      adattaColonna();
      statoPannello(); misuraCassetto(); marginiPopup();
      requestAnimationFrame(function () { mappa.invalidateSize(); misuraRotolo(); scorriInFondo(); });
    });
  }
  statoPannello();
  adattaColonna();
  // i popup non si aprono sotto i controlli: Leaflet, aprendo un popup, sposta la mappa quanto basta a tenerlo dentro
  // questi margini, a destra dello zoom e sopra il riquadro delle coordinate (in basso a sinistra). Si rifanno quando
  // cambia la misura della mappa o il pixel di gioco, e a ogni clic sulla mappa prima che Leaflet apra il popup (in
  // cattura), perche' il riquadro delle coordinate col valore del calore va a capo
  function marginiPopup() {
    var c = mappa.getContainer().getBoundingClientRect(), gp = U6.pixel();
    var zoom = mappa.zoomControl ? mappa.zoomControl.getContainer().getBoundingClientRect() : null;
    var coord = el('coordinate').getBoundingClientRect();
    var sinistra = zoom && zoom.width ? Math.ceil(zoom.right - c.left) + 4 : 5;
    var sotto = (coord.height ? Math.ceil(c.bottom - coord.top) : Math.ceil(22 + 14 * gp)) + 4;
    L.Popup.prototype.options.autoPanPaddingTopLeft = L.point(sinistra, 5);
    L.Popup.prototype.options.autoPanPaddingBottomRight = L.point(5, sotto);
  }
  mappa.on('resize', marginiPopup);
  mappa.getContainer().addEventListener('click', marginiPopup, true);
  // la scala dei pixel cambia l'altezza della testata e della colonna, e con loro la misura della mappa: Leaflet se ne
  // accorge solo al ridimensionamento della finestra, quindi glielo si dice; i segni dei luoghi e delle note sono a
  // pixel di gioco, gli sprite a pixel dello schermo
  document.addEventListener('u6:preferenze', function () {
    requestAnimationFrame(function () {
      adattaColonna();
      mappa.invalidateSize(); marginiPopup(); costruisciLuoghi(); disegnaNote(); cursoreAnkh(); misuraCassetto(); misuraRotolo();
      disegnaCompagnia(); ridisegnaStrati(true, true, true); aggiornaVivo(true);
      bott.firma = ''; if (strade) strade.preferenze(); rifaiBotteghe();
      if (stratoPorte) ridisegna(stratoPorte, true);
    });
  });
  // F6.6: lo spoiler cambia che cosa si vede delle botteghe
  document.addEventListener('u6:spoiler', rifaiBotteghe);
  window.addEventListener('resize', function () { adattaColonna(); cursoreAnkh(); });
  // la testata ha cambiato altezza (le etichette entrano o no: U6.adattaTestata, onda 1 D10): la carta e la colonna
  // cominciano piu' in alto o piu' in basso, e Leaflet va avvisato
  document.addEventListener('u6:testata', function () {
    requestAnimationFrame(function () { adattaColonna(); mappa.invalidateSize(); marginiPopup(); misuraCassetto(); misuraRotolo(); });
  });
  el('vivo').checked = leggi('vivo', true);   // onda 1, D8: acceso di serie
  el('segui').checked = leggi('segui', false);
  // riaccendendo «Dal vivo» i personaggi tornano all'ora del gioco (decisione 10)
  el('vivo').addEventListener('change', function () { if (el('vivo').checked) { oraScelta = null; giornoScelto = null; } accendiVivo(); });
  el('segui').addEventListener('change', accendiVivo);
  aggiornaDidascalia();

  var json = U6.dati;
  function datiSprite() {
    return json('sprite').then(function (d) { return d || {}; }, function () { return {}; });
  }
  // Onda 1, D17: gli oggetti (oggetti_0..5.json, 830 KB) non piu' tutti all'apertura: quelli del livello quando lo si
  // apre (impostaLivello: caricaOggetti), gli altri quando si comincia a cercare. Lo stato dal vivo invece si chiede
  // subito: senza un indirizzo che dica dove guardare, la carta si apre sull'ultima posizione nota (D8)
  Promise.all([json('luoghi'), json('personaggi'), json('libri'), json('categorie'),
    datiSprite(), fogliPronti, api('vivo').then(function (r) { return r; }, function () { return null; })])
    .then(function (r) {
      dati.luoghi = r[0]; dati.personaggi = r[1]; dati.libri = r[2]; dati.categorie = r[3];
      var primo = r[6] && r[6].stato;   // il primo stato: solo per la vista iniziale (lo mostra accendiVivo)
      statoIniziale = primo || null;    // onda 4: la strada chiesta dall'indirizzo parte da qui, prima che accendiVivo lo mostri
      var s = r[4];
      SPRITE.tessera = s.tessera || {};
      SPRITE.foglio = s.foglio || {};
      SPRITE.lato = +s.lato || 16;
      SPRITE.pezzi = s.pezzi && typeof s.pezzi === 'object' ? s.pezzi : {};
      SPRITE.png = s.png && typeof s.png === 'object' ? s.png : {};
      // le tessere doppie, nelle forme che sprite.json puo' portare; se non ne porta, quelle dei veicoli
      if (s.doppie && typeof s.doppie === 'object') Object.keys(s.doppie).forEach(function (t) { SPRITE.doppie[t] = s.doppie[t]; });
      (s.larghe || []).forEach(function (t) { SPRITE.doppie[t] = [2, (SPRITE.doppie[t] || [1, 1])[1]]; });
      (s.alte || []).forEach(function (t) { SPRITE.doppie[t] = [(SPRITE.doppie[t] || [1, 1])[0], 2]; });
      if (!s.doppie && !s.larghe && !s.alte) SPRITE.doppie = L.extend({}, DOPPIE_DI_SERIE);
      figure = {}; tele = {}; urlTele = {};   // niente di composto prima dei dati e dei fogli
      dati.personaggi.forEach(function (p) { perNumero[p.id] = p; });
      dati.luoghi.forEach(function (l) { luoghiEn[l.en] = l; });
      U6.Disegno.avvia(mappa, { contenitore: el('tavolozza-disegno'), dopoModifica: function () {}, cambia: dopoTavolozza });
      var cerca = new URLSearchParams(location.search), q;
      if ((q = /^\d+$/.exec(cerca.get('nota') || ''))) notaDaAprire = +q[0];
      if ((q = /^\d+$/.exec(cerca.get('png') || ''))) pngDaAprire = +q[0];   // dal Diario e dai Personaggi: il personaggio
      if ((q = /^\d{1,2}$/.exec(cerca.get('ora') || '')) && +q[0] < 24) { oraScelta = +q[0]; el('ora').value = q[0]; }
      // dai Personaggi, per una voce d'agenda legata a un giorno: il giorno della settimana di quella voce (1-7)
      if ((q = /^[1-7]$/.exec(cerca.get('giorno') || ''))) giornoScelto = +q[0];
      var luogoDaAprire = cerca.get('luogo');   // dal Diario: il luogo di una riga
      avviaStrade();
      pannelloStrati();
      pannelloCronaca(leggiAnnali());   // prima di impostaLivello, che chiede il calore
      avviaEsplorata();                 // dopo la partita degli Annali, prima del livello
      marginiPopup();
      testoOra();
      oraDisegnata = firmaOra();
      costruisciIndice();
      var g = el('voce-guida') ? JSON.parse(el('voce-guida').textContent) : null;   // onda 4: «Mostratemelo» della guida
      var h = leggiHash() || (g ? { lv: g.punto.z, z: g.punto.zoom, x: g.punto.x, y: g.punto.y } : null), l = luoghiEn[luogoDaAprire], pp = pngDaAprire !== null ? perNumero[pngDaAprire] : null;
      // ?png=N senza la posizione nell'indirizzo: la carta va dov'e' il personaggio a quest'ora (con «Dal vivo», appena
      // si sa l'ora del gioco: apriPngChiesto)
      var pos = !h && !l && pp ? oraAttivita(pp, oraCorrente()) : null;
      pngDaCentrare = !!pos;
      // senza indirizzo: l'ultima posizione nota della compagnia (D8), se no il castello di Britain
      var qui = !h && !l && !pos && primo && primo.x != null && +primo.z >= 0 && +primo.z <= 5 ? { x: +primo.x, y: +primo.y, z: +primo.z } : null;
      impostaLivello(h ? h.lv : l ? l.z : pos ? pos.z : qui ? qui.z : 0, h ? { x: h.x, y: h.y, z: h.z } : l ? { x: l.x, y: l.y, z: 5 } :
        pos ? { x: pos.x, y: pos.y, z: 6 } : qui ? { x: qui.x, y: qui.y, z: 5 } : { x: 307, y: 352, z: 4 });
      if (l && l.z === livello) setTimeout(function () { L.popup().setLatLng(ll(l.x, l.y)).setContent(popupLuogo(l)).openOn(mappa); }, 400);
      if (g) setTimeout(function () { popupGuida(g); }, 400);
      zoomPrima = mappa.getZoom();
      // onda 4: ?strada=<meta> (dal Diario e dalla guida) apre «Come ci arrivo» con la strada gia' chiesta
      if (strade && /^[a-z]{3,8}:[^<>]{1,80}$/.test(cerca.get('strada') || '')) leggiConosciuti().then(function () { strade.verso(cerca.get('strada')); });
      caricaVia();
      caricaTraguardi();
      leggiConosciuti().then(function () { disegnaVicini(); });
      caricaNote();
      if (pp && el('vivo').checked && oraScelta === null) attesaPng = setTimeout(apriPngChiesto, 4000);
      accendiVivo();
      if (pp && !attesaPng) apriPngChiesto();
      caricaRotolo().then(function () { primoViaggio(!primo && rotolo.partita === 0); });
      leggiPresi();
      setInterval(function () { if (!document.hidden) { caricaRotolo(); leggiPresi(); } }, 15000);
      cursoreAnkh();
      misuraCassetto();
      misuraRotolo();
      aggiornaModuli();
    });
}());
