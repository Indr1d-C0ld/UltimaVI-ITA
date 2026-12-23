/* Ritratti personali (F5.3, decisione D17a): il dialogo che fa di un'immagine del disco un ritratto del gioco (56x64
   pixel, solo colori della tavolozza di Ultima VI) e lo carica sul sito; e le chiamate all'API per elencarli,
   accenderli, spegnerli ed eliminarli. Il gioco lo cambia mappa/ritratti.py, che gioca.sh chiama prima di
   avviarlo: un ritratto caricato entra nel gioco al prossimo avvio.

   Si carica dopo comune.js (che sta nella testa), nella pagina che lo usa:
     piede(['assets/ritratti.js', 'assets/<pagina>.js']);

   U6.Ritratti.apri(chiave, nome, originaleUrl) -> Promise
     apre il dialogo: un'immagine dal disco (o trascinata sul dialogo), il ritaglio 56:64 da trascinare (rotella e
     cursore per la misura; da tastiera, sul ritaglio, frecce e + -), la riduzione alla tavolozza col colore piu'
     vicino o col retino (Floyd-Steinberg attenuato), l'anteprima a 2x accanto all'originale (a 1x se le due non entrano in
     fila), e «Conferma», che manda il PNG RGBA 56x64 con i soli colori ammessi ad api.php?azione=ritratto_carica.
     La promessa da' la risposta dell'API ({chiave, caricato, attivo, immagine}) dopo il caricamento, null se il
     dialogo si chiude senza; e' rifiutata solo per una chiave non valida. originaleUrl si puo' omettere (di serie
     U6.Ritratti.originale(chiave)); nome e' quello da mostrare nel titolo.
   U6.Ritratti.chiavePng(n), U6.Ritratti.chiaveAvatar(k)  'png-005' (n 2-255), 'avatar-3' (k 0-11); null fuori
   U6.Ritratti.originale(chiave)   l'immagine del gioco: assets/u6/ritratti/NNN.png o avatar-K.png
   U6.Ritratti.elenco()            promessa della risposta di api.php?azione=ritratti (stati in inc/api_ritratti.php)
   U6.Ritratti.attiva(chiave, v), U6.Ritratti.elimina(chiave)   promesse delle risposte di ritratto_attiva e
                                   ritratto_elimina (con {errore} se non riescono)
   Evento su document, a operazione riuscita: 'u6:ritratto', detail {chiave, azione: 'caricato' | 'acceso' |
   'spento' | 'eliminato', risposta}.

   Le chiavi: 'png-NNN' e' la voce NNN-1 di PORTRAIT.A/B, cioe' assets/u6/ritratti/NNN.png (per quasi tutti i PNG il
   numero dell'attore; Exodus, attore 188, usa la 191); 'avatar-K' la faccia K dell'Avatar (PORTRAIT.Z). Dettagli in
   testa a mappa/ritratti.py.
   I colori ammessi, gli stessi di ritratti.py e di inc/api_ritratti.php (chi ne cambia uno cambia gli altri): quelli
   di assets/u6/tavolozza.json meno gli indici e0-fb, che il motore fa ruotare (il ritratto lampeggerebbe), e ff, che
   il dialogo del gioco disegna trasparente. Il colore piu' vicino si misura in OKLab, dove la distanza e' quella che
   vede l'occhio (con la formula «redmean» in RGB il retino seminava sul volto puntini viola). I pixel
   trasparenti dell'immagine di partenza diventano pergamena (31), il fondo dei dialoghi del gioco.

   Il dialogo segue COMPONENTI.md: rotolo di base.css, pixel interi (il ritaglio e le anteprime sono multipli di
   --px, le anteprime ingrandite di fattori interi e pixelated), solo colori della tavolozza nel disegno (il nero 00
   e il bianco 0f del riquadro, il retino 00 fuori). Le poche regole di impaginazione stanno in un foglio che lo
   script aggiunge una volta, nel livello «ritratti»: vince base.css e perde con i fogli delle pagine, che le possono
   cambiare. La CSP le ammette (style-src 'unsafe-inline'); l'immagine si legge con createImageBitmap, senza
   indirizzi blob: che la CSP (img-src 'self' data:) non ammette. */
(function () {
  'use strict';

  var U6 = window.U6;
  if (!U6) return;

  var LARGO = 56, ALTO = 64;
  var CHIAVE = /^(?:png-(?:00[2-9]|0[1-9][0-9]|1[0-9][0-9]|2[0-4][0-9]|25[0-5])|avatar-(?:[0-9]|1[01]))$/;
  var MASSIMO_FILE = 25 * 1024 * 1024;       // l'immagine di partenza: oltre, il browser la decodificherebbe a fatica
  var LATO_RITAGLIO = 160;                   // il riquadro del ritaglio, in pixel di gioco (se entra)
  var LATO_MINIMO = 256;                     // ... ma almeno tanti px CSS: alla scala 1 sarebbe troppo piccolo
  var INGRANDIMENTO_MASSIMO = 8;
  var FONDO = [0xff, 0xf7, 0xc3];            // 31 la pergamena: sotto i pixel trasparenti della partenza

  function esclusi(i) { return (i >= 0xe0 && i <= 0xfb) || i === 0xff; }

  // --- tavolozza -------------------------------------------------------------------------------------------------
  var tavolozza = null;

  // [[r, g, b], ...] dei colori ammessi, senza doppioni
  function colori() {
    if (!tavolozza) {
      tavolozza = fetch('assets/u6/tavolozza.json', { credentials: 'same-origin' }).then(function (r) {
        if (!r.ok) throw new Error('tavolozza: ' + r.status);
        return r.json();
      }).then(function (t) {
        var visti = {}, lista = [];
        for (var i = 0; i < 256; i++) {
          if (esclusi(i)) continue;
          var hex = t.colori[(i < 16 ? '0' : '') + i.toString(16)];
          if (!/^#[0-9a-f]{6}$/i.test(hex || '') || visti[hex]) continue;
          visti[hex] = true;
          var n = parseInt(hex.slice(1), 16);
          lista.push([n >> 16, (n >> 8) & 255, n & 255]);
        }
        return lista;
      });
      tavolozza.catch(function () { tavolozza = null; });   // al prossimo dialogo si riprova
    }
    return tavolozza;
  }

  // un colore sRGB nello spazio OKLab (Bjorn Ottosson, 2020): la distanza li' e' vicina a quella che vede l'occhio
  function lineare(v) { v /= 255; return v <= 0.04045 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); }
  function oklab(r, g, b) {
    r = lineare(r); g = lineare(g); b = lineare(b);
    var l = Math.cbrt(0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b);
    var m = Math.cbrt(0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b);
    var s = Math.cbrt(0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b);
    return [0.2104542553 * l + 0.7936177850 * m - 0.0040720468 * s, 1.9779984951 * l - 2.4285922050 * m + 0.4505937099 * s,
      0.0259040371 * l + 0.7827717662 * m - 0.8086757660 * s];
  }

  // il colore ammesso piu' vicino (in OKLab), con la memoria dei colori gia' visti
  function cercatore(lista) {
    var memoria = new Map(), lab = lista.map(function (c) { return oklab(c[0], c[1], c[2]); });
    return function (r, g, b) {
      var k = (r << 16) | (g << 8) | b, c = memoria.get(k);
      if (c) return c;
      var q = oklab(r, g, b), dist = Infinity;
      for (var i = 0; i < lista.length; i++) {
        var dl = q[0] - lab[i][0], da = q[1] - lab[i][1], db = q[2] - lab[i][2], d = dl * dl + da * da + db * db;
        if (d < dist) { dist = d; c = lista[i]; }
      }
      memoria.set(k, c);
      return c;
    };
  }

  // i pixel RGBA 56x64 portati nei colori ammessi: col colore piu' vicino o col retino (Floyd-Steinberg a serpentina,
  // con tre quarti dell'errore: con l'errore intero la tavolozza del gioco, povera di toni della pelle, semina sul
  // volto puntini viola e azzurri)
  var FORZA_RETINO = 0.75;

  function riduciAiColori(pixel, cerca, retino) {
    var n = LARGO * ALTO, uscita = new Uint8ClampedArray(n * 4), lavoro = new Float32Array(n * 3);
    for (var k = 0; k < n; k++) {
      var a = pixel[k * 4 + 3] / 255;
      for (var j = 0; j < 3; j++) lavoro[k * 3 + j] = pixel[k * 4 + j] * a + FONDO[j] * (1 - a);
    }
    var spargi = function (x, y, e, peso) {
      if (x < 0 || x >= LARGO || y >= ALTO) return;
      var q = (y * LARGO + x) * 3;
      lavoro[q] += e[0] * peso; lavoro[q + 1] += e[1] * peso; lavoro[q + 2] += e[2] * peso;
    };
    for (var y = 0; y < ALTO; y++) {
      var verso = retino && y % 2 ? -1 : 1;
      for (var i = 0; i < LARGO; i++) {
        var x = verso > 0 ? i : LARGO - 1 - i, p = y * LARGO + x;
        var r = Math.max(0, Math.min(255, Math.round(lavoro[p * 3])));
        var g = Math.max(0, Math.min(255, Math.round(lavoro[p * 3 + 1])));
        var b = Math.max(0, Math.min(255, Math.round(lavoro[p * 3 + 2])));
        var c = cerca(r, g, b);
        uscita[p * 4] = c[0]; uscita[p * 4 + 1] = c[1]; uscita[p * 4 + 2] = c[2]; uscita[p * 4 + 3] = 255;
        if (!retino) continue;
        var e = [(lavoro[p * 3] - c[0]) * FORZA_RETINO, (lavoro[p * 3 + 1] - c[1]) * FORZA_RETINO,
          (lavoro[p * 3 + 2] - c[2]) * FORZA_RETINO];
        spargi(x + verso, y, e, 7 / 16);
        spargi(x - verso, y + 1, e, 3 / 16);
        spargi(x, y + 1, e, 5 / 16);
        spargi(x + verso, y + 1, e, 1 / 16);
      }
    }
    return uscita;
  }

  // --- chiavi e API ----------------------------------------------------------------------------------------------
  function chiavePng(n) {
    n = Number(n);
    return Number.isInteger(n) && n >= 2 && n <= 255 ? 'png-' + String(n).padStart(3, '0') : null;
  }
  function chiaveAvatar(k) {
    k = Number(k);
    return Number.isInteger(k) && k >= 0 && k <= 11 ? 'avatar-' + k : null;
  }
  function originale(chiave) {
    return CHIAVE.test(chiave) ? 'assets/u6/ritratti/' + chiave.replace(/^png-/, '') + '.png' : '';
  }

  function annuncia(chiave, azione, risposta) {
    document.dispatchEvent(new CustomEvent('u6:ritratto', { detail: { chiave: chiave, azione: azione, risposta: risposta } }));
  }

  function elenco() { return U6.api('ritratti'); }

  function attiva(chiave, vero) {
    return U6.api('ritratto_attiva', { chiave: chiave, attivo: !!vero }).then(function (r) {
      if (r && !r.errore) annuncia(chiave, vero ? 'acceso' : 'spento', r);
      return r;
    });
  }

  function elimina(chiave) {
    return U6.api('ritratto_elimina', { chiave: chiave }).then(function (r) {
      if (r && !r.errore) annuncia(chiave, 'eliminato', r);
      return r;
    });
  }

  // il PNG va com'e' nel corpo della richiesta (U6.api manda JSON): stessa intestazione anti-CSRF di ogni scrittura
  function manda(chiave, blob) {
    return fetch('api.php?azione=ritratto_carica&chiave=' + encodeURIComponent(chiave), {
      method: 'POST', credentials: 'same-origin', body: blob,
      headers: { 'Content-Type': 'image/png', 'X-Richiesta': 'u6mappa' }
    }).then(function (r) {
      return r.json().catch(function () { return { errore: 'risposta illeggibile del server (' + r.status + ')' }; });
    }, function () { return { errore: 'il server non risponde: riprovate' }; });
  }

  // --- il foglio del dialogo -------------------------------------------------------------------------------------
  var STILE = '@layer ritratti {\n' +
    /* largo quanto serve alle due colonne; almeno 640 px, perche' il testo in Lettura non segue --px */
    'dialog.dialogo-ritratto { width: min(max(calc(430 * var(--px)), 640px), calc(100vw - 24px)); }\n' +
    '.dialogo-ritratto .ritratto-lavoro { display: flex; flex-wrap: wrap; align-items: flex-start;' +
    ' gap: calc(8 * var(--px)); margin: calc(4 * var(--px)) 0; }\n' +
    '.dialogo-ritratto .ritratto-lavoro[hidden] { display: none; }\n' +
    '.dialogo-ritratto .ritratto-ritaglio, .dialogo-ritratto .ritratto-destra { flex: none; max-width: 100%; }\n' +
    /* il cursore in un blocco suo: in linea, sulla linea di base del testo, allungava l'etichetta di una frazione */
    '.dialogo-ritratto .ritratto-zoom { display: block; }\n' +
    '.dialogo-ritratto .ritratto-tela { display: block; touch-action: none; cursor: move; background: #000000; }\n' +   /* 00 */
    '.dialogo-ritratto .ritratto-tela:focus-visible { outline: var(--px) dashed var(--fuoco); outline-offset: var(--px); }\n' +
    '.dialogo-ritratto .ritratto-ritaglio label { margin-bottom: 0; }\n' +
    '.dialogo-ritratto .ritratto-aiuto { flex: 1 1 100%; margin: 0; }\n' +
    '.dialogo-ritratto .ritratto-destra .scelte { margin: 0; }\n' +
    '.dialogo-ritratto .ritratto-confronto { display: flex; gap: calc(8 * var(--px)); margin: calc(6 * var(--px)) 0 0; }\n' +
    '.dialogo-ritratto figure { margin: 0; }\n' +
    '.dialogo-ritratto .ritratto-confronto img, .dialogo-ritratto .ritratto-confronto canvas { display: block;' +
    ' image-rendering: pixelated; width: calc(var(--scala-anteprima, 2) * 56 * var(--px));' +
    ' height: calc(var(--scala-anteprima, 2) * 64 * var(--px)); background: var(--carta-2); }\n' +
    '.dialogo-ritratto figcaption { font-family: var(--f-narrativa); font-size: var(--corpo);' +
    ' line-height: var(--interlinea); margin-top: calc(2 * var(--px)); }\n' +
    '.dialogo-ritratto .scegli-file { margin: calc(4 * var(--px)) 0; }\n' +
    '.dialogo-ritratto .ritratto-originale-assente { width: calc(var(--scala-anteprima, 2) * 56 * var(--px));' +
    ' height: calc(var(--scala-anteprima, 2) * 64 * var(--px)); margin: 0; background: var(--carta-2); }\n' +
    '}\n';

  function foglio() {
    if (document.getElementById('u6-ritratti-stile')) return;
    var s = document.createElement('style');
    s.id = 'u6-ritratti-stile';
    s.textContent = STILE;
    document.head.appendChild(s);
  }

  // --- il dialogo ------------------------------------------------------------------------------------------------
  var aperto = null;   // la promessa del dialogo aperto: uno alla volta
  var numero = 0;

  function apri(chiave, nome, originaleUrl) {
    if (!CHIAVE.test(String(chiave))) return Promise.reject(new Error('chiave del ritratto non valida: ' + chiave));
    if (aperto) return aperto;
    foglio();
    aperto = new Promise(function (risolvi) { dialogo(chiave, nome, originaleUrl || originale(chiave), risolvi); });
    aperto.then(function () { aperto = null; });
    return aperto;
  }

  function dialogo(chiave, nome, origUrl, risolvi) {
    var id = 'ritratto-' + (++numero), apritore = document.activeElement, esito = null, esc = U6.esc;
    var d = document.createElement('dialog');
    d.className = 'dialogo-ritratto';
    d.setAttribute('aria-labelledby', id + '-titolo');
    d.innerHTML =
      '<form method="dialog">' +
      '<h2 id="' + id + '-titolo">Ritratto personale' + (nome ? ': ' + esc(nome) : '') + '</h2>' +
      '<p class="nota-grigia">Scegliete un\'immagine: ritagliate il volto e il sito la porta nei colori del gioco. ' +
      'Entra nel gioco al prossimo avvio, e si torna all\'originale quando volete. Resta ' +
      'privata: l\'Archivio vi avvisa se una schermata da condividere la mostra, anche dopo che l\'avete cambiata o ' +
      'tolta (per questo una sua copia resta nella parte privata del sito).</p>' +
      '<p class="scegli-file"><button type="button" class="apri-file">Scegli un\'immagine…</button> ' +
      '<input type="file" class="nascosto" accept="image/*" tabindex="-1" aria-hidden="true"></p>' +
      '<div class="ritratto-lavoro" hidden>' +
      '<div class="ritratto-ritaglio">' +
      '<canvas class="ritratto-tela" tabindex="0" role="img" aria-describedby="' + id + '-aiuto" ' +
      'aria-label="Ritaglio del volto"></canvas>' +
      '<label>Ingrandimento <input type="range" class="ritratto-zoom" min="1" max="' + INGRANDIMENTO_MASSIMO +
      '" step="0.01" value="1"></label>' +
      '</div>' +
      '<div class="ritratto-destra">' +
      '<div class="scelte" role="group" aria-label="Riduzione ai colori del gioco">' +
      '<button type="button" class="attivo" aria-pressed="true" data-modo="vicino">Colore più vicino</button>' +
      '<button type="button" aria-pressed="false" data-modo="retino">Retino</button></div>' +
      '<div class="ritratto-confronto">' +
      '<figure><img class="ritratto-originale" alt="Il ritratto originale del gioco" width="56" height="64">' +
      '<figcaption>Originale</figcaption></figure>' +
      '<figure><canvas class="ritratto-anteprima" width="56" height="64" role="img" ' +
      'aria-label="Anteprima del ritratto personale, nei colori del gioco"></canvas>' +
      '<figcaption>Personale</figcaption></figure>' +
      '</div></div>' +
      '<p class="nota-grigia ritratto-aiuto" id="' + id + '-aiuto">Trascinate il riquadro sul volto; la rotella o il ' +
      'cursore ne cambiano la misura. Da tastiera, sul ritaglio: le frecce lo spostano, + e − lo stringono e lo ' +
      'allargano.</p></div>' +
      '<p class="caricamento" role="status" hidden><span class="ankh-gira" aria-hidden="true"></span> Un momento…</p>' +
      '<p class="errore-modulo" role="alert" hidden></p>' +
      '<p class="pulsanti"><button type="button" class="annulla">Annulla</button> ' +
      '<button type="button" class="primario conferma" disabled>Conferma</button></p>' +
      '</form>';
    var $ = function (s) { return d.querySelector(s); };
    var input = $('input[type="file"]'), lavoro = $('.ritratto-lavoro'), tela = $('.ritratto-tela');
    var zoom = $('.ritratto-zoom'), anteprima = $('.ritratto-anteprima'), conferma = $('.conferma');
    var penna = anteprima.getContext('2d', { willReadFrequently: true });
    var errore = $('.errore-modulo'), attesa = $('.caricamento'), imgOrig = $('.ritratto-originale');

    // lo stato del ritaglio, in pixel dell'immagine: centro (cx, cy) e larghezza cw (l'altezza e' cw * 64 / 56)
    var bmp = null, cx = 0, cy = 0, cw = 0, retino = false, cerca = null, vista = null, disegno = 0;
    var trascina = null, inviando = false;

    var mostraErrore = function (t) { errore.textContent = t || ''; errore.hidden = !t; };

    imgOrig.addEventListener('error', function () {
      var vuoto = document.createElement('p');
      vuoto.className = 'ritratto-originale-assente nota-grigia';
      vuoto.textContent = 'Nessun originale';
      imgOrig.replaceWith(vuoto);
    });
    imgOrig.src = origUrl;

    var massimo = function () { return Math.min(bmp.width, bmp.height * LARGO / ALTO); };
    var limita = function () {
      cw = Math.max(Math.min(cw, massimo()), Math.min(massimo(), 7));
      var ch = cw * ALTO / LARGO;
      cx = Math.max(cw / 2, Math.min(bmp.width - cw / 2, cx));
      cy = Math.max(ch / 2, Math.min(bmp.height - ch / 2, cy));
    };

    // le misure: la scala delle anteprime (2 se le due stanno in fila a 2x, se no 1) e il riquadro del ritaglio, un
    // multiplo del pixel di gioco: accanto alle anteprime se c'e' posto (cedendo spazio a loro), se no sopra
    var misura = function () {
      if (!bmp) return;
      var px = U6.pixel(), dpr = window.devicePixelRatio || 1, form = d.querySelector('form');
      var cs = getComputedStyle(form), largo = form.clientWidth - parseFloat(cs.paddingLeft) - parseFloat(cs.paddingRight);
      var scala = 2 * 2 * LARGO * px + 8 * px <= largo ? 2 : 1;
      var obiettivo = Math.max(LATO_RITAGLIO * px, LATO_MINIMO), accanto = largo - (scala * 2 * LARGO + 16) * px;
      var lato = accanto >= Math.min(obiettivo, 96 * px) ? Math.min(obiettivo, accanto) : Math.min(obiettivo, largo);
      lato = Math.max(px * 40, Math.floor(lato / px) * px);
      tela.style.width = tela.style.height = lato + 'px';
      $('.ritratto-ritaglio').style.width = lato + 'px';
      var fisico = Math.round(lato * dpr);
      if (tela.width !== fisico) { tela.width = fisico; tela.height = fisico; }
      d.style.setProperty('--scala-anteprima', String(scala));
      // l'immagine ridotta una volta alla misura della vista: trascinando si ridisegna solo quella
      var s = Math.min(fisico / bmp.width, fisico / bmp.height), w = Math.max(1, Math.round(bmp.width * s));
      var h = Math.max(1, Math.round(bmp.height * s)), cella = Math.max(1, Math.round(px * dpr));
      // fuori dal ritaglio il retino del gioco: un pixel di gioco nero si', uno no
      var trama = document.createElement('canvas');
      trama.width = trama.height = 2 * cella;
      var t = trama.getContext('2d');
      t.fillStyle = '#000000';   /* 00 */
      t.fillRect(0, 0, cella, cella);
      t.fillRect(cella, cella, cella, cella);
      vista = { tela: riduciA(bmp, 0, 0, bmp.width, bmp.height, w, h), s: w / bmp.width,
        ox: Math.floor((fisico - w) / 2), oy: Math.floor((fisico - h) / 2), cella: cella, lato: fisico,
        trama: tela.getContext('2d').createPattern(trama, 'repeat') };
      ridisegna();
    };

    var ridisegna = function () {
      if (disegno) return;
      disegno = requestAnimationFrame(function () {
        disegno = 0;
        disegnaRitaglio();
        disegnaAnteprima();
      });
    };

    var disegnaRitaglio = function () {
      if (!vista) return;
      var g = tela.getContext('2d'), v = vista, c = v.cella;
      g.fillStyle = '#000000';   /* 00 */
      g.fillRect(0, 0, v.lato, v.lato);
      g.drawImage(v.tela, v.ox, v.oy);
      var ch = cw * ALTO / LARGO;
      var x = Math.round(v.ox + (cx - cw / 2) * v.s), y = Math.round(v.oy + (cy - ch / 2) * v.s);
      var w = Math.max(2, Math.round(cw * v.s)), h = Math.max(2, Math.round(ch * v.s));
      g.fillStyle = v.trama;
      g.fillRect(0, 0, v.lato, y);
      g.fillRect(0, y + h, v.lato, v.lato - y - h);
      g.fillRect(0, y, x, h);
      g.fillRect(x + w, y, v.lato - x - w, h);
      // il riquadro: bianco (0f) dentro un filo nero (00), un pixel di gioco ciascuno
      g.fillStyle = '#000000';   /* 00 */
      g.fillRect(x - 2 * c, y - 2 * c, w + 4 * c, c); g.fillRect(x - 2 * c, y + h + c, w + 4 * c, c);
      g.fillRect(x - 2 * c, y - c, c, h + 2 * c); g.fillRect(x + w + c, y - c, c, h + 2 * c);
      g.fillStyle = '#ffffff';   /* 0f */
      g.fillRect(x - c, y - c, w + 2 * c, c); g.fillRect(x - c, y + h, w + 2 * c, c);
      g.fillRect(x - c, y, c, h); g.fillRect(x + w, y, c, h);
    };

    var disegnaAnteprima = function () {
      if (!bmp || !cerca) return;
      var ch = cw * ALTO / LARGO;
      var piccolo = riduciA(bmp, cx - cw / 2, cy - ch / 2, cw, ch, LARGO, ALTO);
      var pixel = piccolo.getContext('2d').getImageData(0, 0, LARGO, ALTO).data;
      penna.putImageData(new ImageData(riduciAiColori(pixel, cerca, retino), LARGO, ALTO), 0, 0);
    };

    var impostaZoom = function (z) {
      z = Math.max(1, Math.min(INGRANDIMENTO_MASSIMO, z));
      cw = massimo() / z;
      zoom.value = String(z);
      limita();
      ridisegna();
    };

    var carica = function (file) {
      mostraErrore('');
      if (!file) return;
      if (file.size > MASSIMO_FILE) { mostraErrore('L\'immagine è troppo grande (al massimo 25 MB).'); return; }
      if (!window.createImageBitmap) { mostraErrore('Questo browser non sa leggere le immagini qui.'); return; }
      Promise.all([createImageBitmap(file), colori()]).then(function (r) {
        if (bmp && bmp.close) bmp.close();
        bmp = r[0];
        cerca = cercatore(r[1]);
        cx = bmp.width / 2; cy = bmp.height / 2; cw = massimo();
        zoom.value = '1';
        limita();
        lavoro.hidden = false;
        conferma.disabled = false;
        $('.apri-file').textContent = 'Scegli un\'altra immagine…';
        misura();
      }, function (e) {
        mostraErrore(/tavolozza/.test(e && e.message) ? 'La tavolozza del gioco non si carica: riprovate.' :
          'Il browser non sa leggere questo file: serve un\'immagine (PNG, JPEG, GIF, WebP…).');
      });
    };

    // --- gli eventi
    $('.apri-file').addEventListener('click', function () { input.click(); });
    input.addEventListener('change', function () { carica(input.files && input.files[0]); input.value = ''; });
    d.addEventListener('dragover', function (e) { e.preventDefault(); });
    d.addEventListener('drop', function (e) {
      e.preventDefault();
      if (e.dataTransfer && e.dataTransfer.files && e.dataTransfer.files[0]) carica(e.dataTransfer.files[0]);
    });

    zoom.addEventListener('input', function () { impostaZoom(parseFloat(zoom.value) || 1); });
    tela.addEventListener('wheel', function (e) {
      if (!bmp) return;
      e.preventDefault();
      impostaZoom(massimo() / cw * (e.deltaY < 0 ? 1.1 : 1 / 1.1));
    }, { passive: false });

    // dal punto della tela (px CSS) al punto dell'immagine
    var inImmagine = function (e) {
      var r = tela.getBoundingClientRect(), k = vista.lato / r.width;
      return [((e.clientX - r.left) * k - vista.ox) / vista.s, ((e.clientY - r.top) * k - vista.oy) / vista.s];
    };
    tela.addEventListener('pointerdown', function (e) {
      if (!bmp || !vista || e.button !== 0) return;
      var p = inImmagine(e), ch = cw * ALTO / LARGO;
      if (Math.abs(p[0] - cx) > cw / 2 || Math.abs(p[1] - cy) > ch / 2) { cx = p[0]; cy = p[1]; limita(); ridisegna(); }
      trascina = { dx: p[0] - cx, dy: p[1] - cy, id: e.pointerId };
      tela.setPointerCapture(e.pointerId);
      e.preventDefault();
    });
    tela.addEventListener('pointermove', function (e) {
      if (!trascina || e.pointerId !== trascina.id) return;
      var p = inImmagine(e);
      cx = p[0] - trascina.dx; cy = p[1] - trascina.dy;
      limita();
      ridisegna();
    });
    var lascia = function (e) { if (trascina && e.pointerId === trascina.id) trascina = null; };
    tela.addEventListener('pointerup', lascia);
    tela.addEventListener('pointercancel', lascia);
    tela.addEventListener('keydown', function (e) {
      if (!bmp) return;
      var passo = cw * (e.shiftKey ? 0.25 : 0.05), fatto = true;
      if (e.key === 'ArrowLeft') cx -= passo;
      else if (e.key === 'ArrowRight') cx += passo;
      else if (e.key === 'ArrowUp') cy -= passo;
      else if (e.key === 'ArrowDown') cy += passo;
      else if (e.key === '+' || e.key === '=') { impostaZoom(massimo() / cw * 1.1); return e.preventDefault(); }
      else if (e.key === '-' || e.key === '−') { impostaZoom(massimo() / cw / 1.1); return e.preventDefault(); }
      else fatto = false;
      if (!fatto) return;
      e.preventDefault();
      limita();
      ridisegna();
    });

    d.querySelectorAll('[data-modo]').forEach(function (b) {
      b.addEventListener('click', function () {
        retino = b.getAttribute('data-modo') === 'retino';
        d.querySelectorAll('[data-modo]').forEach(function (o) {
          o.classList.toggle('attivo', o === b);
          o.setAttribute('aria-pressed', o === b ? 'true' : 'false');
        });
        ridisegna();
      });
    });

    // durante l'invio il dialogo resta aperto (Esc compreso): la risposta dice se il ritratto e' arrivato
    $('.annulla').addEventListener('click', function () { if (!inviando) d.close(); });
    d.addEventListener('cancel', function (e) { if (inviando) e.preventDefault(); });
    conferma.addEventListener('click', function () {
      if (!bmp || conferma.disabled) return;
      mostraErrore('');
      conferma.disabled = true;
      attesa.hidden = false;
      inviando = true;
      disegnaAnteprima();
      anteprima.toBlob(function (blob) {
        if (!blob) {
          attesa.hidden = true; conferma.disabled = false; inviando = false;
          mostraErrore('Il ritratto non si prepara: riprovate.');
          return;
        }
        manda(chiave, blob).then(function (r) {
          attesa.hidden = true;
          inviando = false;
          if (!r || r.errore || !r.chiave) {
            conferma.disabled = false;
            mostraErrore('Non caricato: ' + ((r && r.errore) || 'risposta inattesa') + '.');
            return;
          }
          esito = r;
          annuncia(chiave, 'caricato', r);
          d.close();
        });
      }, 'image/png');
    });

    var ridimensiona = function () { misura(); };
    window.addEventListener('resize', ridimensiona);
    document.addEventListener('u6:preferenze', ridimensiona);
    d.addEventListener('close', function () {
      window.removeEventListener('resize', ridimensiona);
      document.removeEventListener('u6:preferenze', ridimensiona);
      if (disegno) cancelAnimationFrame(disegno);
      if (bmp && bmp.close) bmp.close();
      d.remove();
      if (apritore && apritore.isConnected && apritore.focus) apritore.focus();
      risolvi(esito);
    });

    document.body.appendChild(d);
    d.showModal();
  }

  // Una parte dell'immagine (sx, sy, sw, sh) ridotta a w x h: prima a meta' piu' volte, poi l'ultimo passo, perche'
  // un solo drawImage da una foto grande a 56x64 salterebbe dei pixel (sfarfallio e dettagli persi)
  function riduciA(fonte, sx, sy, sw, sh, w, h) {
    var c, g;
    while (sw > 2 * w && sh > 2 * h) {
      var nw = Math.max(w, Math.round(sw / 2)), nh = Math.max(h, Math.round(sh / 2));
      c = document.createElement('canvas');
      c.width = nw; c.height = nh;
      g = c.getContext('2d');
      g.imageSmoothingQuality = 'high';
      g.drawImage(fonte, sx, sy, sw, sh, 0, 0, nw, nh);
      fonte = c; sx = 0; sy = 0; sw = nw; sh = nh;
    }
    c = document.createElement('canvas');
    c.width = w; c.height = h;
    g = c.getContext('2d', { willReadFrequently: true });
    g.imageSmoothingQuality = 'high';
    g.drawImage(fonte, sx, sy, sw, sh, 0, 0, w, h);
    return c;
  }

  U6.Ritratti = { apri: apri, chiavePng: chiavePng, chiaveAvatar: chiaveAvatar, originale: originale,
    elenco: elenco, attiva: attiva, elimina: elimina };
}());
