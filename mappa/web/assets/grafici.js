/* Grafici a pixel per le pagine del sito: U6.Grafici (PROGETTO_F5.md 3.2 e 3.7). Senza librerie: ogni funzione
   riceve dati semplici e restituisce il testo HTML di un grafico, da mettere nella pagina con innerHTML.

   Le misure sono in pixel di gioco: un SVG ha il viewBox in pixel di gioco ed e' largo calc(N * var(--px)), con
   shape-rendering crispEdges e ogni forma a coordinate intere, cosi' i bordi restano netti a ogni scala. Le linee
   sono rettangoli larghi un pixel (niente tratti che il browser sfuma). Le scritte sono in U6 Pergamena, che ha
   ogni carattere largo 8 pixel di gioco: la larghezza di un testo si conosce prima di disegnarlo, e gli allineamenti
   a destra o al centro cadono comunque su un pixel intero.

   Ogni grafico e' una <figure> con il titolo, una descrizione e il pulsante «Mostra i numeri», che lo sostituisce
   con una tabella (il colore non e' mai l'unica informazione). I colori sono classi (le regole sono nel foglio della
   pagina, oggi assets/css/pagine/statistiche.css): solo token della tavolozza, quindi il tema «a lume di candela» li
   cambia da solo. Le mappe di calore sono immagini data: disegnate su un canvas con i colori della tavolozza (la CSP
   del sito permette img-src data:).

   F5.6: le linee di confronto fra partite (linee), l'anello delle parti di un tutto (anello), le barre divergenti di
   guadagni e perdite (divergenti) e i segni degli eventi sui gradini (opz.segni: i segni del karma con la causa). */
(function () {
  'use strict';
  var U6 = window.U6, esc = U6.esc;
  var CAR = 8;                 // un carattere di U6 Pergamena, in pixel di gioco
  var ALTO_CAR = 8;            // e la sua altezza: la linea di base e' sotto la riga 6, una riga per le discese
  var progressivo = 0;
  var MESI_BREVI = ['gen', 'feb', 'mar', 'apr', 'mag', 'giu', 'lug', 'ago', 'set', 'ott', 'nov', 'dic'];
  var GIORNI_BREVI = ['L', 'M', 'M', 'G', 'V', 'S', 'D'];
  var GIORNI = ['lunedì', 'martedì', 'mercoledì', 'giovedì', 'venerdì', 'sabato', 'domenica'];

  function nuovoId(p) { progressivo += 1; return 'g-' + p + '-' + progressivo; }
  // 1234567 -> "1.234.567"
  function numero(v) {
    if (typeof v !== 'number' || !isFinite(v)) return String(v == null ? '' : v);
    return Math.round(v).toLocaleString('it-IT');
  }
  // la larghezza di un testo in U6 Pergamena
  function largo(t) { return String(t).length * CAR; }
  function stileMisura(l, a) {
    return 'width:calc(' + l + ' * var(--px));height:calc(' + a + ' * var(--px))';
  }

  // --- la cornice comune ------------------------------------------------------------------------------------------
  // tabella: { intestazioni: [..], numeriche: [bool..] (colonne a destra), righe: [[..], ..] } (testo semplice)
  function tabella(t) {
    var num = t.numeriche || [];
    var cella = function (tag, v, i) { return '<' + tag + (num[i] ? ' class="numero"' : '') + '>' + esc(v) + '</' + tag + '>'; };
    return '<table class="tabella-scheda">' + (t.didascalia ? '<caption>' + esc(t.didascalia) + '</caption>' : '') +
      '<thead><tr>' + t.intestazioni.map(function (h, i) { return cella('th', h, i); }).join('') + '</tr></thead><tbody>' +
      t.righe.map(function (r) { return '<tr>' + r.map(function (v, i) { return cella('td', v, i); }).join('') + '</tr>'; }).join('') +
      '</tbody></table>';
  }

  // o: { titolo, descrizione, disegno (HTML), tabella, classe }
  function figura(o) {
    var t = nuovoId('titolo'), d = nuovoId('descr');
    return '<figure class="grafico' + (o.classe ? ' ' + o.classe : '') + '" aria-labelledby="' + t + '" aria-describedby="' + d + '">' +
      '<figcaption class="grafico-testa"><span id="' + t + '" class="grafico-titolo">' + esc(o.titolo) + '</span>' +
      (o.tabella ? ' <button type="button" class="come-link mostra-numeri" aria-expanded="false">Mostra i numeri</button>' : '') +
      '</figcaption>' +
      (o.descrizione ? '<p id="' + d + '" class="grafico-descrizione nota-grigia">' + esc(o.descrizione) + '</p>' :
        '<p id="' + d + '" class="nascosto">' + esc(o.titolo) + '</p>') +
      '<div class="grafico-disegno">' + o.disegno + '</div>' +
      (o.tabella ? '<div class="grafico-numeri" hidden>' + tabella(o.tabella) + '</div>' : '') +
      '</figure>';
  }

  // un SVG in pixel di gioco, con titolo e descrizione per i lettori di schermo
  function svg(l, a, corpo, o) {
    var t = nuovoId('svg-t'), d = nuovoId('svg-d');
    return '<svg class="grafico-svg' + (o && o.classe ? ' ' + o.classe : '') + '" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ' + l + ' ' + a +
      '" style="' + stileMisura(l, a) + '" shape-rendering="crispEdges" role="img" aria-labelledby="' + t + ' ' + d + '">' +
      '<title id="' + t + '">' + esc(o && o.titolo || '') + '</title><desc id="' + d + '">' + esc(o && o.descrizione || '') + '</desc>' +
      corpo + '</svg>';
  }

  // un rettangolo pieno a coordinate intere (w, h almeno 1); classe per il colore, titolo facoltativo (il suggerimento)
  function rett(x, y, w, h, classe, titolo) {
    return '<rect x="' + x + '" y="' + y + '" width="' + Math.max(1, w) + '" height="' + Math.max(1, h) + '"' +
      (classe ? ' class="' + classe + '"' : '') + (titolo ? '><title>' + esc(titolo) + '</title></rect>' : '/>');
  }
  // un testo in U6 Pergamena; x e' l'inizio: per allinearlo a destra lo si sposta di largo(t)
  function scritta(x, y, t, classe) {
    return '<text x="' + x + '" y="' + y + '"' + (classe ? ' class="' + classe + '"' : '') + '>' + esc(t) + '</text>';
  }

  // Il pulsante «Mostra i numeri»: la tabella al posto del disegno (e viceversa). Un solo ascoltatore per la pagina
  document.addEventListener('click', function (e) {
    var b = e.target.closest && e.target.closest('.mostra-numeri');
    if (!b) return;
    var f = b.closest('.grafico'), disegno = f && f.querySelector('.grafico-disegno'), numeri = f && f.querySelector('.grafico-numeri');
    if (!disegno || !numeri) return;
    var mostra = numeri.hidden;
    numeri.hidden = !mostra;
    disegno.hidden = mostra;
    b.setAttribute('aria-expanded', String(mostra));
    b.textContent = mostra ? 'Mostra il grafico' : 'Mostra i numeri';
  });

  // --- barre orizzontali ------------------------------------------------------------------------------------------
  // Le barre a gradini con la rampa della fiamma, 33 in alto e 3a in basso (una riga di pixel per colore, otto righe:
  // la luce viene da nord-est). Il nome e il valore sono testo della pagina, la barra un piccolo SVG: l'elenco si
  // legge anche senza vederlo. voci: [{ nome, valore, testo (il valore scritto; di serie il numero), tessera (o icona:
  // l'HTML di un'immagine al posto della tessera, per le figure che il foglio ridotto non ha), dopo (HTML gia' sicuro dopo
  // il valore: il bollo «stima»),
  // titolo (il suggerimento), classe (un colore pieno al posto della fiamma, con il contorno nero come la barra del
  // karma: le fasce) }]. opz: { titolo, descrizione, larghezza (pixel di gioco disponibili), nomeMax (in caratteri,
  // di serie 18), intestazioni (per la tabella), massimo (la scala; di serie il valore piu' alto) }. Dove il nome non
  // entra accanto alla barra (il telefono) sta sopra.
  function barra(l, classe) {
    var s = '';
    if (classe) s = rett(0, 0, l, 8, 'contorno') + (l > 2 ? rett(1, 1, l - 2, 6, classe) : '');
    else for (var i = 0; i < 8; i++) s += rett(0, i, l, 1, 'fiamma-' + i);
    return '<svg class="barra-svg" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ' + l + ' 8" style="' + stileMisura(l, 8) +
      '" shape-rendering="crispEdges" aria-hidden="true" focusable="false">' + s + '</svg>';
  }

  function testoVoce(v) { return v.testo != null ? String(v.testo) : numero(v.valore); }

  function barre(voci, opz) {
    opz = opz || {};
    var W = Math.max(96, Math.floor(opz.larghezza || 320));
    var conIcona = voci.some(function (v) { return v.tessera || v.icona; });
    var nomeCar = Math.min(opz.nomeMax || 18, Math.max.apply(null, voci.map(function (v) { return String(v.nome).length; }).concat(1)));
    var valCar = Math.max.apply(null, voci.map(function (v) { return testoVoce(v).length; }).concat(1));
    // i bolli dopo il valore (v.dopo: «stima») prendono posto accanto: si conta il loro testo visibile
    var dopo = Math.max.apply(null, voci.map(function (v) {
      return v.dopo ? String(v.dopo).replace(/<span class="nascosto">[^<]*<\/span>/g, '').replace(/<[^>]*>/g, '').trim().length * CAR + 12 : 0;
    }).concat(0));
    var icona = conIcona ? 20 : 0, nome = nomeCar * CAR + 6, valore = valCar * CAR + 4 + dopo;
    var resta = W - icona - nome - valore;
    var impilate = resta < 64;
    // impilate, e il valore non lascia alla barra almeno 40 pixel: la barra prende la riga e il valore va sotto
    var aCapo = impilate && W - icona - valore < 40;
    var lunga = Math.max(8, aCapo ? W - icona - 4 : (impilate ? W - icona - valore : resta));
    var max = opz.massimo || Math.max.apply(null, voci.map(function (v) { return +v.valore || 0; }).concat(1));
    var righe = voci.map(function (v) {
      var val = Math.max(0, +v.valore || 0), l = val > 0 ? Math.max(1, Math.round(val / max * lunga)) : 0;
      return '<li class="barra-voce"' + (v.titolo ? ' title="' + esc(v.titolo) + '"' : '') + '>' +
        (conIcona ? '<span class="barra-icona">' + (v.icona || (v.tessera ? U6.tesseraHtml(v.tessera) : '')) + '</span>' : '') +
        '<span class="barra-nome"' + (impilate ? '' : ' style="width:calc(' + nome + ' * var(--px))"') + '>' + esc(v.nome) + '</span>' +
        '<span class="barra-misura">' + (l ? barra(l, v.classe) : '') + '<span class="barra-valore numero">' + esc(testoVoce(v)) +
        '</span>' + (v.dopo || '') + '</span></li>';
    }).join('');
    return figura({
      titolo: opz.titolo, descrizione: opz.descrizione,
      classe: 'grafico-barre' + (impilate ? ' impilate' : '') + (aCapo ? ' a-capo-valore' : '') + (conIcona ? ' con-icona' : ''),
      disegno: '<ol class="barre" aria-label="' + esc(opz.titolo) + '">' + righe + '</ol>',
      tabella: { intestazioni: opz.intestazioni || ['Voce', 'Valore'], numeriche: [false, true],
        righe: voci.map(function (v) { return [v.nome, testoVoce(v)]; }) }
    });
  }

  // --- colonne ----------------------------------------------------------------------------------------------------
  // Andamenti per sessione: una colonna per voce, larga fino a una tessera (16 pixel di gioco), faccia 39 con la luce 36
  // in alto e a destra e il buio 3b a sinistra. Se non entrano tutte, restano le ultime. voci: [{ nome (per la
  // tabella e il suggerimento), valore, testo, etichetta (breve, sotto l'asse) }]; opz: { titolo, descrizione,
  // larghezza, altezza (di serie 64), testoMassimo (la scritta della scala), etichette: [prima, ultima] sotto l'asse
  // (di serie quelle della prima e dell'ultima colonna mostrata), intestazioni }.
  function colonne(voci, opz) {
    opz = opz || {};
    var W = Math.max(96, Math.floor(opz.larghezza || 320)), H = opz.altezza || 64;
    var max = Math.max.apply(null, voci.map(function (v) { return +v.valore || 0; }).concat(1));
    var scala = opz.testoMassimo || numero(max);
    var sin = 0, su = ALTO_CAR + 3;
    var spazio = W - sin;
    var cw = Math.max(2, Math.min(16, Math.floor(spazio / Math.max(1, voci.length)) - 1));
    var entrano = Math.max(1, Math.floor((spazio + 1) / (cw + 1)));
    var mostrate = voci.slice(-entrano);
    var base = su + H, alto = base + 2 + ALTO_CAR + 2, corpo = '';
    // la scala: il massimo sopra, con il segno della sua altezza; la riga di base in fondo
    corpo += scritta(0, 7, 'fino a ' + scala, 'scritta');
    corpo += rett(sin, base, mostrate.length * (cw + 1), 1, 'filo');
    mostrate.forEach(function (v, i) {
      var h = (+v.valore || 0) > 0 ? Math.max(1, Math.round((+v.valore) / max * (H - 1))) : 0;
      if (!h) return;
      var x = sin + i * (cw + 1), y = base - h, t = (v.nome ? v.nome + ': ' : '') + testoVoce(v);
      corpo += '<g><title>' + esc(t) + '</title>' + rett(x, y, cw, h, 'colonna');
      if (cw >= 3) corpo += rett(x, y, 1, h, 'colonna-buio') + rett(x + cw - 1, y, 1, h, 'colonna-luce');
      corpo += rett(x, y, cw, 1, 'colonna-luce') + '</g>';
    });
    // le date sotto l'asse: quelle date, o le etichette della prima e dell'ultima colonna mostrata
    var et = opz.etichette || [mostrate[0] && mostrate[0].etichetta, mostrate.length > 1 && mostrate[mostrate.length - 1].etichetta];
    if (et[0]) corpo += scritta(sin, base + 2 + 7, et[0], 'scritta');
    if (et[1] && mostrate.length > 1) {
      var fine = sin + mostrate.length * (cw + 1) - 1;
      if (fine - largo(et[1]) > sin + largo(et[0] || '') + CAR) corpo += scritta(fine - largo(et[1]) + 1, base + 2 + 7, et[1], 'scritta');
    }
    var larghezza = Math.max(sin + mostrate.length * (cw + 1), largo('fino a ' + scala));
    return figura({
      titolo: opz.titolo, descrizione: opz.descrizione, classe: 'grafico-colonne',
      disegno: svg(larghezza, alto, corpo, { titolo: opz.titolo, descrizione: opz.descrizione }),
      tabella: { intestazioni: opz.intestazioni || ['Voce', 'Valore'], numeriche: [false, true],
        righe: voci.map(function (v) { return [v.nome, testoVoce(v)]; }) }
    });
  }

  // --- gradini ----------------------------------------------------------------------------------------------------
  // Una linea a gradini (il karma, l'oro: cambiano a scatti), fatta di rettangoli larghi un pixel. Piu' punti nella
  // stessa colonna di pixel diventano un tratto verticale dal piu' basso al piu' alto. punti: [{ x (numero: minuti di
  // gioco o millisecondi), y }] in ordine di x. opz: { titolo, descrizione, larghezza, altezza (della zona del
  // disegno; di serie maxY - minY + 1 fino a 100), minY, maxY, xMin, xMax, bande: [{ da, a, classe, nome }] (le
  // fasce del karma, dal basso), segniY: [valori], testoY(v), segniX: [{ x, testo }], fine (la linea continua fino in
  // fondo), tabella }.
  function gradini(punti, opz) {
    opz = opz || {};
    var W = Math.max(96, Math.floor(opz.larghezza || 320));
    var ys = punti.map(function (p) { return p.y; }), xs = punti.map(function (p) { return p.x; });
    var minY = opz.minY != null ? opz.minY : (ys.length ? Math.min.apply(null, ys) : 0);
    var maxY = opz.maxY != null ? opz.maxY : (ys.length ? Math.max.apply(null, ys) : 1);
    if (maxY <= minY) maxY = minY + 1;
    var H = opz.altezza || Math.min(100, maxY - minY + 1);
    var xMin = opz.xMin != null ? opz.xMin : (xs.length ? Math.min.apply(null, xs) : 0);
    var xMax = opz.xMax != null ? opz.xMax : (xs.length ? Math.max.apply(null, xs) : 1);
    if (xMax <= xMin) xMax = xMin + 1;
    var testoY = opz.testoY || numero;
    var segniY = opz.segniY || [minY, maxY];
    var sin = Math.max.apply(null, segniY.map(function (v) { return largo(testoY(v)); })) + 4;
    var bandaW = opz.bande ? 6 : 0;
    var x0 = sin + bandaW, pw = W - x0, alto = 1 + H + 3 + ALTO_CAR + 1;
    var Y = function (v) { return 1 + (H - 1) - Math.round((v - minY) / (maxY - minY) * (H - 1)); };
    var X = function (x) { return x0 + Math.round((x - xMin) / (xMax - xMin) * (pw - 1)); };
    var corpo = '';
    // le bande (fasce del karma), alternando la carta, e a sinistra i loro colori con il contorno nero
    (opz.bande || []).forEach(function (b, i) {
      var y1 = Y(Math.min(b.a, maxY)), y2 = Y(Math.max(b.da, minY));
      corpo += rett(x0, y1, pw, y2 - y1 + 1, i % 2 ? 'banda-b' : 'banda-a', b.nome);
      corpo += rett(sin, y1, bandaW - 1, y2 - y1 + 1, 'contorno') + rett(sin + 1, y1 + 1, bandaW - 3, Math.max(1, y2 - y1 - 1), b.classe, b.nome);
    });
    if (!opz.bande) corpo += rett(x0, 1 + H, pw, 1, 'filo');   // la riga di base
    segniY.forEach(function (v) {
      var t = testoY(v), y = Y(v);
      corpo += scritta(sin - 4 - largo(t), Math.min(alto - 4, Math.max(7, y + 3)), t, 'scritta');
    });
    // la linea: colonne di pixel con il primo, l'ultimo, il minimo e il massimo dei punti che ci cadono
    var col = [];
    punti.forEach(function (p) {
      var x = X(p.x), y = Y(p.y), c = col[col.length - 1];
      if (c && c.x === x) { c.ultimo = y; c.min = Math.min(c.min, y); c.max = Math.max(c.max, y); } else col.push({ x: x, ultimo: y, min: y, max: y });
    });
    var d = '';
    var r = function (x, y, w, h) { d += 'M' + x + ' ' + y + 'h' + w + 'v' + h + 'h' + (-w) + 'z'; };
    col.forEach(function (c, i) {
      var prec = col[i - 1], lo = c.min, hi = c.max;
      if (prec) { lo = Math.min(lo, prec.ultimo); hi = Math.max(hi, prec.ultimo); }
      r(c.x, lo, 1, hi - lo + 1);
      var dopo = col[i + 1] ? col[i + 1].x : (opz.fine ? x0 + pw : c.x + 1);
      if (dopo - c.x > 1) r(c.x + 1, c.ultimo, dopo - c.x - 1, 1);
    });
    if (d) corpo += '<path class="linea" d="' + d + '"/>';
    // i segni degli eventi sulla linea (opz.segni: [{ x, y, classe, titolo, href }], i segni del karma con la causa): un
    // rombo di 5 pixel col contorno nero, nel colore della classe; con href e' un collegamento (alla riga del diario)
    (opz.segni || []).forEach(function (sg) {
      var sx = Math.max(x0 + 2, Math.min(x0 + pw - 3, X(sg.x))), sy = Math.max(3, Math.min(H - 2, Y(sg.y)));
      var r = rett(sx - 1, sy - 2, 3, 5, 'contorno') + rett(sx - 2, sy - 1, 5, 3, 'contorno') + rett(sx - 1, sy - 1, 3, 3, sg.classe || 'segno') +
        rett(sx, sy - 2, 1, 1, sg.classe || 'segno') + rett(sx, sy + 2, 1, 1, sg.classe || 'segno') +
        rett(sx - 2, sy, 1, 1, sg.classe || 'segno') + rett(sx + 2, sy, 1, 1, sg.classe || 'segno');
      var t = '<title>' + esc(sg.titolo || '') + '</title>';
      corpo += sg.href ? '<a class="segno-grafico" href="' + esc(sg.href) + '" aria-label="' + esc(sg.titolo || '') + '">' + t + r + '</a>' :
        '<g class="segno-grafico">' + t + r + '</g>';
    });
    // i segni dell'asse orizzontale: il primo dall'inizio, l'ultimo finisce al bordo, gli altri centrati
    var occupato = -Infinity;
    (opz.segniX || []).forEach(function (s, i, tutti) {
      var t = s.testo, x = X(s.x), l = largo(t);
      var da = i === 0 ? x : (i === tutti.length - 1 ? Math.min(x0 + pw - l, x - l + 1) : x - Math.floor(l / 2 / CAR) * CAR);
      da = Math.max(x0, Math.min(da, x0 + pw - l));
      if (da < occupato + CAR) return;
      corpo += rett(x, 1 + H, 1, 2, 'filo') + scritta(da, 1 + H + 3 + 7, t, 'scritta');
      occupato = da + l;
    });
    return figura({
      titolo: opz.titolo, descrizione: opz.descrizione, classe: 'grafico-gradini',
      disegno: svg(W, alto, corpo, { titolo: opz.titolo, descrizione: opz.descrizione }),
      tabella: opz.tabella
    });
  }

  // --- linee di confronto ----------------------------------------------------------------------------------------
  // Fino a quattro linee a gradini sullo stesso asse (il confronto fra partite, 3.6), ognuna con il suo colore e il suo
  // tratto, perche' il colore non sia l'unica differenza: piena, a puntini, a trattini, a tratto e punto. In fondo a ogni
  // linea la sua etichetta, scostata in verticale quanto serve perche' non se ne sovrappongano due. serie: [{ nome,
  // etichetta (breve, al piu' 10 caratteri), punti: [{ x, y }] in ordine di x }]; opz: { titolo, descrizione,
  // larghezza, altezza (64), minY, maxY, segniY, testoY, segniX: [{ x, testo }], tabella }.
  var TRATTI = [null, [1, 1], [3, 1], [3, 1, 1, 1]];
  function linee(serie, opz) {
    opz = opz || {};
    var W = Math.max(120, Math.floor(opz.larghezza || 320)), H = opz.altezza || 64;
    var tutti = [];
    serie.forEach(function (s) { s.punti.forEach(function (p) { tutti.push(p); }); });
    var ys = tutti.map(function (p) { return p.y; }), xs = tutti.map(function (p) { return p.x; });
    var minY = opz.minY != null ? opz.minY : (ys.length ? Math.min.apply(null, ys) : 0);
    var maxY = opz.maxY != null ? opz.maxY : (ys.length ? Math.max.apply(null, ys) : 1);
    if (maxY <= minY) maxY = minY + 1;
    var xMin = xs.length ? Math.min.apply(null, xs) : 0, xMax = xs.length ? Math.max.apply(null, xs) : 1;
    if (xMax <= xMin) xMax = xMin + 1;
    var testoY = opz.testoY || numero, segniY = opz.segniY || [minY, maxY];
    var sin = Math.max.apply(null, segniY.map(function (v) { return largo(testoY(v)); })) + 4;
    var etich = serie.map(function (s) { return String(s.etichetta || s.nome).slice(0, 10); });
    var destra = Math.max.apply(null, etich.map(largo).concat(0)) + 4;
    var x0 = sin, pw = Math.max(24, W - sin - destra), alto = 1 + H + 3 + ALTO_CAR + 1;
    var Y = function (v) { return 1 + (H - 1) - Math.round((v - minY) / (maxY - minY) * (H - 1)); };
    var X = function (x) { return x0 + Math.round((x - xMin) / (xMax - xMin) * (pw - 1)); };
    var corpo = rett(x0, 1 + H, pw, 1, 'filo');
    segniY.forEach(function (v) {
      var t = testoY(v);
      corpo += scritta(sin - 4 - largo(t), Math.min(alto - 4, Math.max(7, Y(v) + 3)), t, 'scritta') + rett(x0, Y(v), 2, 1, 'filo');
    });
    var fini = [];
    serie.forEach(function (s, k) {
      var tratto = TRATTI[k % TRATTI.length], passo = 0, d = '';
      // un pixel della linea si disegna se il tratto lo vuole: il tratto conta i pixel lungo la linea
      var pixel = function (x, y) {
        var on = true;
        if (tratto) {
          var giro = tratto.reduce(function (a, b) { return a + b; }, 0), q = passo % giro, acc = 0;
          on = false;
          for (var i = 0; i < tratto.length; i++) { acc += tratto[i]; if (q < acc) { on = i % 2 === 0; break; } }
        }
        passo += 1;
        if (on) d += 'M' + x + ' ' + y + 'h1v1h-1z';
      };
      var prec = null;
      s.punti.forEach(function (p) {
        var x = X(p.x), y = Y(p.y);
        if (prec) {
          for (var xx = prec.x + 1; xx <= x; xx++) pixel(xx, prec.y);
          var a = Math.min(prec.y, y), b = Math.max(prec.y, y);
          for (var yy = a; yy <= b; yy++) if (yy !== prec.y) pixel(x, yy);
        } else pixel(x, y);
        prec = { x: x, y: y };
      });
      if (prec) {
        for (var xx = prec.x + 1; xx < x0 + pw; xx++) pixel(xx, prec.y);
        fini.push({ y: prec.y, k: k });
      }
      if (d) corpo += '<path class="serie-' + k + '" d="' + d + '"/>';
    });
    // le etichette in fondo: dall'alto in basso, ognuna almeno una riga sotto la precedente
    fini.sort(function (a, b) { return a.y - b.y; });
    var occupato = -Infinity;
    fini.forEach(function (f) {
      var y = Math.max(f.y + 3, occupato + ALTO_CAR + 1, 7);
      corpo += rett(x0 + pw + 1, f.y, 2, 1, 'serie-' + f.k) + scritta(x0 + pw + 4, y, etich[f.k], 'etichetta-serie serie-testo-' + f.k);
      occupato = y;
    });
    var fondo = Math.max(alto, occupato + 3);
    var occ = -Infinity;
    (opz.segniX || []).forEach(function (sx, i, tuttiX) {
      var t = sx.testo, x = X(sx.x), l = largo(t);
      var da = i === 0 ? x : (i === tuttiX.length - 1 ? Math.min(x0 + pw - l, x - l + 1) : x - Math.floor(l / 2 / CAR) * CAR);
      da = Math.max(x0, Math.min(da, x0 + pw - l));
      if (da < occ + CAR) return;
      corpo += rett(x, 1 + H, 1, 2, 'filo') + scritta(da, 1 + H + 3 + 7, t, 'scritta');
      occ = da + l;
    });
    var legenda = '<ul class="legenda-serie">' + serie.map(function (s, k) {
      return '<li><svg class="grafico-svg" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 16 3" style="' + stileMisura(16, 3) +
        '" shape-rendering="crispEdges" aria-hidden="true">' + (function () {
          var tr = TRATTI[k % TRATTI.length], h = '', q = 0;
          for (var x = 0; x < 16; x++) {
            var on = true;
            if (tr) { var g = tr.reduce(function (a, b) { return a + b; }, 0), r = q % g, acc = 0; on = false; for (var i = 0; i < tr.length; i++) { acc += tr[i]; if (r < acc) { on = i % 2 === 0; break; } } }
            q += 1;
            if (on) h += rett(x, 1, 1, 1, 'serie-' + k);
          }
          return h;
        }()) + '</svg> <span>' + esc(s.nome) + '</span></li>';
    }).join('') + '</ul>';
    return figura({
      titolo: opz.titolo, descrizione: opz.descrizione, classe: 'grafico-linee',
      disegno: svg(W, fondo, corpo, { titolo: opz.titolo, descrizione: opz.descrizione }) + legenda,
      tabella: opz.tabella
    });
  }

  // --- anello -----------------------------------------------------------------------------------------------------
  // Le parti di un tutto (a segno, sfiorati, mancati) come un anello di pixel, dall'alto in senso orario, con accanto i
  // nomi, i numeri e le percentuali (il colore non e' l'unica informazione). voci: [{ nome, valore, testo, classe }];
  // opz: { titolo, descrizione, diametro (48), spessore (12), intestazioni }. L'anello e' fatto di righe: per ogni riga
  // di pixel, un rettangolo per tratto dello stesso colore
  function anello(voci, opz) {
    opz = opz || {};
    var D = opz.diametro || 48, S = opz.spessore || 12, c = D / 2, rout = D / 2, rin = D / 2 - S;
    var tot = voci.reduce(function (a, v) { return a + Math.max(0, +v.valore || 0); }, 0);
    var limiti = [], acc = 0;
    voci.forEach(function (v) { acc += Math.max(0, +v.valore || 0); limiti.push(tot ? acc / tot : 0); });
    var corpo = '';
    for (var y = 0; y < D; y++) {
      var corsa = null;
      var chiudi = function (xFine) { if (corsa) corpo += rett(corsa.x, y, xFine - corsa.x, 1, corsa.classe); corsa = null; };
      for (var x = 0; x < D; x++) {
        var dx = x + 0.5 - c, dy = y + 0.5 - c, r = Math.sqrt(dx * dx + dy * dy), classe = null;
        if (r <= rout && r >= rin) {
          if (!tot) classe = 'anello-vuoto';
          else {
            var a = Math.atan2(dx, -dy) / (2 * Math.PI);
            if (a < 0) a += 1;
            for (var i = 0; i < limiti.length; i++) if (a < limiti[i] || i === limiti.length - 1) { classe = voci[i].classe || 'anello-' + i; break; }
          }
        }
        if (!corsa || corsa.classe !== classe) { chiudi(x); if (classe) corsa = { x: x, classe: classe }; }
      }
      chiudi(D);
    }
    var pc = function (v) { return tot ? Math.round(100 * Math.max(0, +v.valore || 0) / tot) : 0; };
    var legenda = '<ul class="legenda-anello">' + voci.map(function (v, i) {
      return '<li><svg class="grafico-svg" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 7 7" style="' + stileMisura(7, 7) +
        '" shape-rendering="crispEdges" aria-hidden="true">' + rett(0, 0, 7, 7, 'contorno') + rett(1, 1, 5, 5, v.classe || 'anello-' + i) +
        '</svg> <span class="nome-anello">' + esc(v.nome) + '</span> <span class="numero">' + esc(testoVoce(v)) +
        (tot ? ' · ' + pc(v) + '%' : '') + '</span></li>';
    }).join('') + '</ul>';
    return figura({
      titolo: opz.titolo, descrizione: opz.descrizione, classe: 'grafico-anello',
      disegno: '<div class="anello-e-legenda">' + svg(D, D, corpo, { titolo: opz.titolo, descrizione: voci.map(function (v) {
        return v.nome + ' ' + testoVoce(v) + (tot ? ' (' + pc(v) + '%)' : ''); }).join(', ') }) + legenda + '</div>',
      tabella: { intestazioni: opz.intestazioni || ['Voce', 'Quanti', 'Percentuale'], numeriche: [false, true, true],
        righe: voci.map(function (v) { return [v.nome, testoVoce(v), pc(v) + '%']; }) }
    });
  }

  // --- barre divergenti -------------------------------------------------------------------------------------------
  // Guadagni e perdite intorno allo zero (il karma per causa, il bilancio dell'oro per sessione): a destra i positivi
  // (verde 02), a sinistra i negativi (rosso 04), col contorno nero come la barra del karma; il valore col segno accanto.
  // voci: [{ nome, valore (con il segno), testo, tessera, titolo }]; opz: { titolo, descrizione, larghezza, nomeMax,
  // intestazioni }
  function divergenti(voci, opz) {
    opz = opz || {};
    var W = Math.max(96, Math.floor(opz.larghezza || 320));
    var conIcona = voci.some(function (v) { return v.tessera; });
    var nomeCar = Math.min(opz.nomeMax || 18, Math.max.apply(null, voci.map(function (v) { return String(v.nome).length; }).concat(1)));
    var valCar = Math.max.apply(null, voci.map(function (v) { return testoVoce(v).length; }).concat(1));
    var icona = conIcona ? 20 : 0, nome = nomeCar * CAR + 6, valore = valCar * CAR + 4;
    var impilate = W - icona - nome - valore < 64;
    var lunga = Math.max(16, impilate ? W - icona - valore - 4 : W - icona - nome - valore);
    lunga -= lunga % 2;
    var meta = lunga / 2;
    var max = Math.max.apply(null, voci.map(function (v) { return Math.abs(+v.valore || 0); }).concat(1));
    var righe = voci.map(function (v) {
      var val = +v.valore || 0, l = val ? Math.max(2, Math.round(Math.abs(val) / max * meta)) : 0;
      var x = val < 0 ? meta - l : meta, classe = val < 0 ? 'perdita' : 'guadagno';
      var corpo = rett(meta, 0, 1, 8, 'filo') + (l ? rett(x, 0, l, 8, 'contorno') + (l > 2 ? rett(x + 1, 1, l - 2, 6, classe) : '') : '');
      return '<li class="barra-voce"' + (v.titolo ? ' title="' + esc(v.titolo) + '"' : '') + '>' +
        (conIcona ? '<span class="barra-icona">' + (v.tessera ? U6.tesseraHtml(v.tessera) : '') + '</span>' : '') +
        '<span class="barra-nome"' + (impilate ? '' : ' style="width:calc(' + nome + ' * var(--px))"') + '>' + esc(v.nome) + '</span>' +
        '<span class="barra-misura"><svg class="barra-svg" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ' + lunga + ' 8" style="' +
        stileMisura(lunga, 8) + '" shape-rendering="crispEdges" aria-hidden="true" focusable="false">' + corpo + '</svg>' +
        '<span class="barra-valore numero">' + esc(testoVoce(v)) + '</span></span></li>';
    }).join('');
    return figura({
      titolo: opz.titolo, descrizione: opz.descrizione,
      classe: 'grafico-barre grafico-divergenti' + (impilate ? ' impilate' : '') + (conIcona ? ' con-icona' : ''),
      disegno: '<ol class="barre" aria-label="' + esc(opz.titolo) + '">' + righe + '</ol>',
      tabella: { intestazioni: opz.intestazioni || ['Voce', 'Valore'], numeriche: [false, true],
        righe: voci.map(function (v) { return [v.nome, testoVoce(v)]; }) }
    });
  }

  // --- calendario -------------------------------------------------------------------------------------------------
  // Il calendario reale: una colonna per settimana (da lunedi'), 53 settimane fino al giorno di opz.fine; una casella
  // di 5 pixel per giorno, piu' scura quanto piu' si e' giocato. giorni: { 'AAAA-MM-GG': secondi }; opz: { titolo,
  // descrizione, fine (Date), soglie: [secondi per i livelli 2, 3, 4] (il livello 1 e' "almeno un secondo"),
  // testo(secondi) per i suggerimenti, tabella }.
  function chiaveGiorno(d) {
    return d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') + '-' + String(d.getDate()).padStart(2, '0');
  }
  function livello(v, soglie) {
    if (!v) return 0;
    var l = 1;
    soglie.forEach(function (s) { if (v >= s) l += 1; });
    return l;
  }

  function calendario(giorni, opz) {
    opz = opz || {};
    var fine = opz.fine || new Date(), settimane = opz.settimane || 53, soglie = opz.soglie || [1800, 5400, 10800];
    var testo = opz.testo || function (s) { return numero(s); };
    fine = new Date(fine.getFullYear(), fine.getMonth(), fine.getDate());
    var dow = (fine.getDay() + 6) % 7;                         // 0 = lunedi'
    var inizio = new Date(fine.getFullYear(), fine.getMonth(), fine.getDate() - dow - (settimane - 1) * 7);
    var sin = CAR + 3, su = ALTO_CAR + 3, passo = 6, corpo = '', ultimoMese = -1, occupato = -Infinity;
    for (var w = 0; w < settimane; w++) {
      for (var g = 0; g < 7; g++) {
        var d = new Date(inizio.getFullYear(), inizio.getMonth(), inizio.getDate() + w * 7 + g);
        if (d > fine) break;
        var v = giorni[chiaveGiorno(d)] || 0, x = sin + w * passo, y = su + g * passo;
        if (d.getMonth() !== ultimoMese && g === 0 || w === 0 && g === 0) {
          // il nome del mese sopra la prima settimana che lo comincia, se c'e' posto
          if (d.getDate() <= 7 || w === 0) {
            var nome = MESI_BREVI[d.getMonth()];
            if (x >= occupato + CAR) { corpo += scritta(x, 7, nome, 'scritta'); occupato = x + largo(nome); }
          }
          ultimoMese = d.getMonth();
        }
        corpo += rett(x, y, 5, 5, 'livello-' + livello(v, soglie),
          d.getDate() + ' ' + MESI_BREVI[d.getMonth()] + ' ' + d.getFullYear() + ': ' + (v ? testo(v) : 'niente'));
      }
    }
    [0, 2, 4].forEach(function (g) { corpo += scritta(0, su + g * passo + 6, GIORNI_BREVI[g], 'scritta'); });
    return figura({
      titolo: opz.titolo, descrizione: opz.descrizione, classe: 'grafico-calendario',
      disegno: svg(sin + settimane * passo - 1, su + 7 * passo - 1, corpo, { titolo: opz.titolo, descrizione: opz.descrizione }) +
        legenda(soglie, testo),
      tabella: opz.tabella
    });
  }

  // la legenda dei livelli, in testo: "meno [] [] [] [] [] piu'"
  function legenda(soglie, testo) {
    var c = '';
    for (var l = 0; l <= soglie.length + 1; l++) c += rett(l * 6, 0, 5, 5, 'livello-' + l);
    var voci = ['niente', 'meno di ' + testo(soglie[0])].concat(soglie.map(function (s, i) {
      return soglie[i + 1] ? 'da ' + testo(s) + ' a ' + testo(soglie[i + 1]) : 'da ' + testo(s) + ' in su';
    }));
    return '<p class="legenda-livelli"><span class="spento">meno</span> <svg class="grafico-svg" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ' +
      ((soglie.length + 2) * 6 - 1) + ' 5" style="' + stileMisura((soglie.length + 2) * 6 - 1, 5) + '" shape-rendering="crispEdges" role="img" aria-label="' +
      esc('Livelli: ' + voci.join(', ')) + '">' + c + '</svg> <span class="spento">più</span></p>';
  }

  // --- orologio ---------------------------------------------------------------------------------------------------
  // "A che ora giochi?": sette righe (da lunedi') per ventiquattro ore. Le caselle sono di 7 pixel, e ogni riga ha la
  // sua lettera, se c'e' posto (opz.larghezza almeno 203 pixel di gioco); se no di 5, con le lettere a righe alterne.
  // matrice[giorno][ora] = secondi; opz: { titolo, descrizione, larghezza, testo(secondi), tabella }.
  function orologio(matrice, opz) {
    opz = opz || {};
    var testo = opz.testo || function (s) { return numero(s); };
    var max = 0;
    matrice.forEach(function (r) { r.forEach(function (v) { max = Math.max(max, v); }); });
    var soglie = [max / 8, max / 3, max * 2 / 3].map(function (s) { return Math.max(1, Math.round(s)); });
    var sin = CAR + 3, su = ALTO_CAR + 3, corpo = '';
    var passo = (opz.larghezza || 320) >= sin + 24 * 8 ? 8 : 6, lato = passo - 1;
    // onda 1, D15: con una lettera per riga le righe sono di 9 pixel (caselle 7x8), se no le maiuscole alte 7 pixel si
    // toccavano (L M M G V S D come un blocco solo)
    var passoV = passo === 8 ? 9 : passo, altoCasella = passoV - 1;
    [0, 6, 12, 18].forEach(function (h) { corpo += scritta(sin + h * passo, 7, String(h), 'scritta'); });
    matrice.forEach(function (r, g) {
      if (passo === 8 || g % 2 === 0) corpo += scritta(0, su + g * passoV + altoCasella, GIORNI_BREVI[g], 'scritta');
      r.forEach(function (v, h) {
        corpo += rett(sin + h * passo, su + g * passoV, lato, altoCasella, 'livello-' + livello(v, soglie),
          GIORNI[g] + ', dalle ' + h + ' alle ' + (h + 1) + ': ' + (v ? testo(v) : 'niente'));
      });
    });
    return figura({
      titolo: opz.titolo, descrizione: opz.descrizione, classe: 'grafico-orologio',
      disegno: svg(sin + 24 * passo - 1, su + 7 * passoV - 1, corpo, { titolo: opz.titolo, descrizione: opz.descrizione }) +
        legenda(soglie, testo),
      tabella: opz.tabella
    });
  }

  // --- linea minima -----------------------------------------------------------------------------------------------
  // La piccola linea di tendenza delle tessere del colpo d'occhio: gradini in un riquadro di l x a pixel di gioco.
  // valori: [numeri] in ordine di tempo; opz: { larghezza (48), altezza (12), titolo (l'alternativa in testo) }.
  // Solo l'SVG, senza figura: accanto c'e' gia' il numero
  function lineaMinima(valori, opz) {
    opz = opz || {};
    var l = opz.larghezza || 48, a = opz.altezza || 12;
    if (!valori || valori.length < 2) return '';
    var min = Math.min.apply(null, valori), max = Math.max.apply(null, valori);
    if (max === min) { max = min + 1; }
    var n = valori.length, d = '', prec = null;
    var r = function (x, y, w, h) { d += 'M' + x + ' ' + y + 'h' + w + 'v' + h + 'h' + (-w) + 'z'; };
    valori.forEach(function (v, i) {
      var x = Math.round(i / (n - 1) * (l - 1)), y = (a - 1) - Math.round((v - min) / (max - min) * (a - 1));
      var xp = i + 1 < n ? Math.round((i + 1) / (n - 1) * (l - 1)) : x + 1;
      if (prec !== null) r(x, Math.min(prec, y), 1, Math.abs(prec - y) + 1);
      else r(x, y, 1, 1);
      if (xp - x > 1) r(x + 1, y, xp - x - 1, 1);
      prec = y;
    });
    return '<svg class="linea-minima" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ' + l + ' ' + a + '" style="' + stileMisura(l, a) +
      '" shape-rendering="crispEdges" role="img" aria-label="' + esc(opz.titolo || 'andamento') + '"><path class="linea" d="' + d + '"/></svg>';
  }

  // --- mappe di calore --------------------------------------------------------------------------------------------
  // Le rampe prese dalla tavolozza (PROGETTO_F5.md 3.2), le stesse dello strato Calore della Mappa (app.js RAMPE),
  // con gli stessi sei gradini e lo stesso verso, perche' «Aprite il calore sulla Mappa» porta dall'una all'altra:
  // dal poco al molto, e il molto e' il colore piu' intenso, piu' chiaro e caldo come una fiamma che si ravviva.
  // Ambra (dal bruno al giallo) per la presenza, fuoco (dal rosso scuro al giallo) per le cadute, mare (dal blu alla
  // schiuma) per i viaggi in nave e, come sulla Mappa, in mongolfiera.
  var RAMPE = {
    ambra: ['#962800', '#be5500', '#eb9200', '#ffba00', '#ffd324', '#ffe749'],   // 3c 3a 38 37 35 33
    fuoco: ['#690000', '#df0000', '#ff4100', '#ff7d00', '#ffbe00', '#ffdf00'],   // 2d 27 e2 e4 e6 e7
    mare: ['#0071ff', '#4196ff', '#7dbeff', '#badfff', '#dbefff', '#ffffff']      // 77 75 73 71 70 0f
  };

  // Il gradino (1-n; 0 per niente) di un valore sulla scala logaritmica fino al massimo, come passoCalore() della
  // Mappa: pochi secondi in un posto si vedono accanto alle ore passate in citta', e la stessa zona ha lo stesso
  // colore sulle due pagine
  function livelloCalore(v, max, n) {
    if (v <= 0) return 0;
    if (max <= 1) return n;
    return 1 + Math.max(0, Math.min(n - 1, Math.floor(Math.log(Math.max(1, v)) / Math.log(max) * n)));
  }

  // Un'immagine data: con le celle colorate, da posare sulla carta del livello. celle: [[cx, cy, valore]...];
  // opz: { lato (celle per lato: 128 in superficie, 32 sotto terra), cella (pixel dell'immagine per cella: 1 in
  // superficie, 8 sotto terra, dove la carta e' di 256 pixel), rampa ('ambra'...), massimo, retino (le celle
  // coprono un pixel si' e uno no, perche' sotto si veda la carta), segni (dati radi: un segno per zona, in
  // superficie) }. null senza canvas.
  function calore(celle, opz) {
    var lato = opz.lato || 128, cella = opz.cella || 1, rampa = RAMPE[opz.rampa] || RAMPE.ambra;
    var c = document.createElement('canvas');
    c.width = c.height = lato * cella;
    var g = c.getContext && c.getContext('2d');
    if (!g) return null;
    var max = opz.massimo || Math.max.apply(null, celle.map(function (x) { return x[2]; }).concat(1));
    // segni: per i dati radi (le battaglie, le cadute) ogni zona e' un segno di 3 x 3 celle, nero col centro a croce nel
    // colore della rampa, che sulla carta del mondo si vede; prima tutti i neri, poi i colori, cosi' due segni vicini si
    // fondono invece di coprirsi
    if (opz.segni && cella === 1) {
      g.fillStyle = '#000000';   // 00
      celle.forEach(function (x) { if (x[2] > 0) g.fillRect(x[0] - 1, x[1] - 1, 3, 3); });
      celle.forEach(function (x) {
        var l = livelloCalore(x[2], max, rampa.length);
        if (!l) return;
        g.fillStyle = rampa[Math.max(2, l) - 1];
        g.fillRect(x[0], x[1] - 1, 1, 3);
        g.fillRect(x[0] - 1, x[1], 3, 1);
      });
      return c.toDataURL('image/png');
    }
    celle.forEach(function (x) {
      var cx = x[0], cy = x[1];
      if (cx < 0 || cy < 0 || cx >= lato || cy >= lato) return;
      var l = livelloCalore(x[2], max, rampa.length);
      if (!l) return;
      g.fillStyle = rampa[l - 1];
      if (!opz.retino || cella < 2) { g.fillRect(cx * cella, cy * cella, cella, cella); return; }
      for (var yy = 0; yy < cella; yy++) {
        for (var xx = (yy % 2); xx < cella; xx += 2) g.fillRect(cx * cella + xx, cy * cella + yy, 1, 1);
      }
    });
    return c.toDataURL('image/png');
  }

  // la legenda di una rampa: una casella per gradino (sei), dal poco al molto, come la rampa del pannello della Mappa
  function legendaCalore(rampa) {
    var r = RAMPE[rampa] || RAMPE.ambra, c = '';
    r.forEach(function (colore, i) { c += '<rect x="' + i * 6 + '" y="0" width="5" height="5" style="fill:' + colore + '"/>'; });
    return '<p class="legenda-livelli"><span class="spento">poco</span> <svg class="grafico-svg" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ' +
      (r.length * 6 - 1) + ' 5" style="' + stileMisura(r.length * 6 - 1, 5) + '" shape-rendering="crispEdges" aria-hidden="true">' + c +
      '</svg> <span class="spento">molto</span></p>';
  }

  U6.Grafici = { figura: figura, tabella: tabella, barre: barre, colonne: colonne, gradini: gradini, calendario: calendario,
    orologio: orologio, lineaMinima: lineaMinima, calore: calore, legendaCalore: legendaCalore, RAMPE: RAMPE,
    linee: linee, anello: anello, divergenti: divergenti, numero: numero, chiaveGiorno: chiaveGiorno, CARATTERE: CAR };
}());
