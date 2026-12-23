/* «Come ci arrivo», le porte e le insegne della Mappa (onda 4, sessione GUIDA).

   1. «Come ci arrivo» (il rotolo #pannello-strada): dalla compagnia (l'ultima posizione nota; senza partita, la sala del
      trono, dove il gioco comincia) a un luogo, una stanza, una bottega, una persona che si conosce o il passo del
      momento. La strada si disegna sulla carta, a puntini col contorno nero (la via percorsa e' una linea piena), coi
      numeri delle tappe; il rotolo la racconta, una riga per tappa, e un clic sulla riga porta la carta li'. Il conto lo
      fa assets/strade_calcolo.js in un Web Worker: la pagina non si ferma. Il worker e dati/strade.json (400 KB, 130
      compressi) partono solo quando si chiede la prima strada. Dal vivo, se la compagnia si sposta la strada si rifa'.
      Lo spoiler: chi non si conosce non e' una meta (salvo con «Tutto»); col velo acceso cio' che sta sotto non si trova e
      non si nomina; porte chiuse a chiave, segrete, sigillate e leve si dicono solo se il giocatore le ha gia' usate (o ha
      la chiave), se no con «Tutto»; il passo del momento non c'e' con «Nessuno».
   2. Le porte d'ingresso, da vicino (zoom 5-8): una punta d'oro sul lato della strada. Da ZOOM_NOMI in su il nome della
      bottega e quando apre, sotto il banco, e i nomi delle stanze che il gioco nomina (dati/porte.json, 7 KB).

   Interfaccia: U6.Strade.avvia(c) la chiama app.js, una volta, con cio' che serve della Mappa (c, sotto); rende
     { pulsante(tipo, chiave) -> l'HTML di «Come ci arrivo» per un popup, verso(chiave), rifai() (le insegne), vivo() (lo
       stato dal vivo e' cambiato), livello() (la carta ha cambiato livello), pannello() (il rotolo si apre), porte(tela,
       coords) (il disegno delle porte, per lo strato su canvas), indice() (le stanze, per la ricerca) }.
   Le mete hanno una chiave: luogo:<nome inglese>, stanza:<id>, bottega:<png>, png:<n>, passo:<missione/passo>,
   punto:<x>,<y>,<z>, guida:<id> (la meta di una voce di dati/guida.json: vale anche sotto il velo e con chi non si conosce
   ancora, perche' la guida la dice gia' a tutti); index.php?strada=<chiave> apre la Mappa con la strada gia' chiesta (dal
   Diario e dalla guida). */
(function () {
  'use strict';
  var U6 = window.U6;
  if (!U6) return;

  var INIZIO = { x: 307, y: 352, z: 0 };        // dove comincia il gioco: la sala del trono
  var ZOOM_PORTE = 5, ZOOM_NOMI = 6;
  var ORO = '#ffcb14', CONTORNO = '#000000';    // 36, 00
  var COLORE = { terra: '#ffffff', acqua: '#55ffff' };   // 0f, 0b
  var RIFAI_DOPO = 3000;                        // dal vivo: la strada si rifa' al piu' ogni tre secondi
  var VOCI = 10;                                // le mete elencate, cercando

  function avvia(c) {
    var L = c.L, el = U6.el, esc = U6.esc, normalizza = U6.normalizza;
    var piccoli = { porte: [], stanze: [], botteghe: {} }, piccoliPronti = null;
    var operaio = null, pronto = null, numero = 0;
    var meta = null, risposta = null, partenza = null, inCorso = false, guasto = '', fattaIl = 0, attesa = 0, sapere = null, sapereIl = 0;
    var passi = null, passiIl = 0;              // i passi del momento (api.php?azione=smarriti)
    var domanda = '', tappaScelta = -1;
    var strato = L.layerGroup(), nomi = L.layerGroup(), firmaNomi = '';

    function dati() {
      if (!piccoliPronti) {
        piccoliPronti = U6.dati('porte').then(function (d) { if (d && Array.isArray(d.porte)) piccoli = d; }, function () { piccoliPronti = null; });
      }
      return piccoliPronti;
    }

    // --- le mete ----------------------------------------------------------------------------------------------------
    function stanzeNote() { var s = c.spoiler(); return piccoli.stanze.filter(function (x) { return x.spoiler <= s && !c.velata(x.punto[0], x.punto[1], x.punto[2]); }); }
    function arrivo(l) { return l.arrivo || 'a ' + l.nome; }
    function metaLuogo(l) {
      return { chiave: 'luogo:' + l.en, nome: l.nome, a: arrivo(l), sotto: c.livelli[l.z], x: l.x, y: l.y, z: l.z, tessera: 614, luogo: l.nome };
    }
    function metaStanza(s) {
      return { chiave: 'stanza:' + s.id, nome: s.nome, a: s.a, sotto: s.edificio, x: s.punto[0], y: s.punto[1], z: s.punto[2], tessera: 614 };
    }
    // il luogo in cui cade un punto («Moonglow»), con la regola di tutto il sito (il castello prima di tutto) e senza quelli
    // sotto il velo
    function zona(d) {
      var l = U6.Botteghe.luogoDi(d, Object.keys(c.luoghiEn).map(function (k) { return c.luoghiEn[k]; })
        .filter(function (x) { return !c.velata(x.x, x.y, x.z); }));
      return l ? l.nome : '';
    }
    function metaPersona(p) {
      var d = c.dove(p);
      return { chiave: 'png:' + p.id, nome: p.nome, a: 'da ' + p.nome, sotto: [zona(d), d.lavoro || 'secondo la sua agenda'].filter(Boolean).join(' · '), x: d.x, y: d.y, z: d.z, persona: p.id };
    }
    // una bottega: chi e' al banco adesso; chiusa, il posto del banco in cui riapre
    function metaBottega(b) {
      var v = c.bottega(b);
      if (!v || !v.dove) return null;
      return { chiave: 'bottega:' + b.png, nome: v.insegna, a: v.anonima ? 'alla bottega' : 'da ' + b.nome, sotto: v.luogo + (v.stato ? ' · ' + v.stato : ''), stato: v.stato,
        chiusa: v.chiusa, x: v.dove.x, y: v.dove.y, z: v.dove.z, persona: b.png, bottega: b };
    }
    function siVede(m) { return !!m && !c.velata(m.x, m.y, m.z); }
    function conosco(p) { return !!p && !!p.nome && p.id !== 1 && (c.spoiler() === 2 || c.noto(p.id)) && !c.morto(p.id) && !c.inCompagnia(p.id); }
    // la meta di una voce della guida: la stanza o la bottega che dice o, se non si puo' nominare, il punto di «Mostratemelo»
    function metaGuida(chiave, id) {
      return Promise.all([U6.dati('guida'), dati(), c.caricaBotteghe()]).then(function (r) {
        var v = (r[0].voci || []).filter(function (x) { return x.id === id; })[0], m = null;
        if (!v) return null;
        var t = String(v.meta || '').split(':');
        if (t[0] === 'stanza') m = piccoli.stanze.filter(function (s) { return s.id === t[1]; }).map(metaStanza)[0];
        if (t[0] === 'bottega') m = c.botteghe().filter(function (b) { return String(b.png) === t[1]; }).map(metaBottega)[0];
        // «Mostratemelo» puo' inquadrare la casella dietro un banco: punto:x,y,z dice allora quella in cui si arriva a piedi
        var q = t[0] === 'punto' ? t[1].split(',') : [v.punto.x, v.punto.y, v.punto.z];
        m = m || { nome: U6.maiuscola(v.punto.nome), a: v.punto.a || 'a destinazione', sotto: '', x: +q[0], y: +q[1], z: +q[2], tessera: 614 };
        m.chiave = chiave; m.guida = true;
        return m;
      });
    }
    // la meta di una chiave: una promessa (il passo lo dice il server, secondo lo spoiler). Una meta che non si puo' dire e'
    // null o, se il perche' non svela niente, { negata: il perche' }
    function metaDi(chiave) {
      var i = String(chiave).indexOf(':'), t = chiave.slice(0, i), k = chiave.slice(i + 1), m = null;
      if (t === 'guida') return metaGuida(chiave, k);
      if (t === 'luogo') m = c.luoghiEn[k] ? metaLuogo(c.luoghiEn[k]) : null;
      if (t === 'png') m = conosco(c.perNumero[+k]) ? metaPersona(c.perNumero[+k]) : null;
      if (t === 'png' && m && !siVede(m)) return Promise.resolve({ negata: m.nome + ' adesso è in una parte di Britannia che non avete ancora esplorato: con lo spoiler su «Nessuno» la strada non si dice.' });
      if (t === 'punto') {
        var p = /^(\d{1,4}),(\d{1,4}),([0-5])$/.exec(k);
        if (p && +p[1] < (+p[3] ? 256 : 1024) && +p[2] < (+p[3] ? 256 : 1024)) m = { chiave: chiave, nome: 'Il punto sulla carta', a: 'nel punto sulla carta', sotto: '', x: +p[1], y: +p[2], z: +p[3], tessera: 614 };
      }
      if (t === 'stanza') return dati().then(function () { return stanzeNote().filter(function (s) { return s.id === k; }).map(metaStanza)[0] || null; });
      if (t === 'bottega') {
        return c.caricaBotteghe().then(function () { return c.botteghe().filter(function (b) { return String(b.png) === k; }).map(metaBottega).filter(siVede)[0] || null; });
      }
      if (t === 'passo') {
        return U6.api('smarriti', null, { passo: k }).then(function (r) {
          if (!r || r.errore || r.coperto || !r.dove) return null;
          var d = r.dove, p = d.png !== null ? c.perNumero[d.png] : null, q = p && !c.inCompagnia(p.id) && !c.morto(p.id) ? c.dove(p) : d;
          return { chiave: chiave, nome: r.titolo, a: p ? 'da ' + p.nome : d.nome ? 'a destinazione' : 'nel punto giusto', sotto: r.fare || r.chiaro || r.indizio, x: q.x, y: q.y, z: q.z,
            persona: p ? p.id : 0, tessera: 691, passo: k };
        });
      }
      return Promise.resolve(siVede(m) ? m : null);
    }
    function figura(m) {
      if (m.bottega) return c.figuraBottega(m.bottega);
      if (m.persona) return c.figura(c.perNumero[m.persona]);
      return U6.tesseraHtml(m.tessera || 614, 0.5);
    }
    // le mete per cio' che si scrive: prima i nomi che cominciano cosi'
    function cerca(q) {
      var tutte = [];
      c.luoghi.forEach(function (l) { tutte.push([l.nome, function () { return metaLuogo(l); }, 0]); });
      stanzeNote().forEach(function (s) { tutte.push([s.nome + ' ' + s.edificio, function () { return metaStanza(s); }, 1]); });
      c.botteghe().forEach(function (b) {
        var v = c.bottega(b);
        if (v) tutte.push([v.insegna + ' ' + (v.anonima ? '' : (b.mestiere || '') + ' ') + v.luogo, function () { return metaBottega(b); }, 2]);
      });
      c.personaggi.forEach(function (p) { if (conosco(p)) tutte.push([p.nome, function () { return metaPersona(p); }, 3]); });
      return tutte.map(function (v) { var i = normalizza(v[0]).indexOf(q); return { i: i, v: v }; }).filter(function (x) { return x.i >= 0; })
        .sort(function (a, b) { return (a.i ? 1 : 0) - (b.i ? 1 : 0) || a.v[2] - b.v[2] || (a.v[0] < b.v[0] ? -1 : 1); })
        .map(function (x) { return x.v[1](); }).filter(siVede).slice(0, VOCI);
    }
    // senza niente di scritto: il passo del momento, le stanze dell'edificio, le botteghe piu' vicine
    function proposte() {
      var da = daDove(), gruppi = [];
      function passiA(m) { return m.z === da.z ? Math.max(Math.abs(m.x - da.x), Math.abs(m.y - da.y)) : Infinity; }
      if (passi && passi.passi && passi.passi.length) {
        gruppi.push(['Il passo del momento', passi.passi.filter(function (p) { return p.strada; }).slice(0, 2).map(function (p) {
          return { chiave: 'passo:' + p.chiave, nome: p.titolo, sotto: p.indizio, tessera: 691 };
        })]);
      }
      var vicine = stanzeNote().map(metaStanza).filter(function (m) { return passiA(m) < 60; }).sort(function (a, b) { return passiA(a) - passiA(b); });
      gruppi.push(['Qui intorno', vicine.slice(0, 5)]);
      gruppi.push(['Botteghe', c.botteghe().map(metaBottega).filter(siVede).filter(function (m) { return passiA(m) < 200; })
        .sort(function (a, b) { return passiA(a) - passiA(b); }).slice(0, 5)]);
      return gruppi.filter(function (g) { return g[1].length; });
    }

    // --- da dove ----------------------------------------------------------------------------------------------------
    function daDove() {
      var s = c.stato();
      if (!s || s.x == null || s.z == null) return { x: INIZIO.x, y: INIZIO.y, z: INIZIO.z, ignota: true };
      return { x: +s.x, y: +s.y, z: +s.z };
    }

    // --- la richiesta -----------------------------------------------------------------------------------------------
    function avviaOperaio() {
      if (pronto) return pronto;
      pronto = new Promise(function (si, no) {
        if (typeof Worker !== 'function') { no(new Error('niente Web Worker')); return; }
        operaio = new Worker(el('pannello-strada').getAttribute('data-calcolo'));
        operaio.onerror = function (e) { if (e.preventDefault) e.preventDefault(); no(new Error(e.message || 'il calcolo non parte')); };
        operaio.onmessage = function (e) {
          var r = e.data;
          if (r.tipo === 'pronto') { si(); return; }
          if (r.n === undefined && r.tipo === 'errore') { no(new Error(r.testo)); return; }
          if (r.n !== numero) return;               // la risposta a una domanda vecchia
          inCorso = false; fattaIl = Date.now();
          if (r.tipo === 'errore') { fallito(r.testo); risposta = null; } else { guasto = ''; risposta = r; }
          tappaScelta = -1;
          mostra(true);
          vivo();                                   // la compagnia puo' essersi mossa mentre si contava
        };
        U6.dati('strade').then(function (d) { operaio.postMessage({ tipo: 'apri', dati: d }); }, no);
      });
      pronto.catch(function () { if (operaio) operaio.terminate(); operaio = null; pronto = null; });
      return pronto;
    }
    // che cosa sa chi gioca dei passaggi (chiavi nello zaino, porte e leve usate): al piu' ogni venti secondi
    function chiediSapere() {
      if (sapere && Date.now() - sapereIl < 20000) return Promise.resolve(sapere);
      return U6.api('strada_stato').then(function (r) { sapere = r && !r.errore ? r : null; sapereIl = Date.now(); return sapere; }, function () { return null; });
    }
    function chiedi() {
      if (!meta) return;
      var n = ++numero, da = daDove(), questa = meta;
      partenza = da; inCorso = true; guasto = '';
      if (!risposta) scrivi();
      Promise.all([avviaOperaio(), chiediSapere(), dati()]).then(function (r) {
        if (n !== numero) return;
        operaio.postMessage({ tipo: 'strada', n: n,
          chi: { da: [da.x, da.y, da.z], a: [questa.x, questa.y, questa.z], persona: !!questa.persona, stato: r[1], tutto: c.spoiler() === 2 },
          nomi: { luoghi: c.luoghi.filter(function (l) { return !c.velata(l.x, l.y, l.z); }).map(function (l) { return { nome: l.nome, arrivo: l.arrivo, x: l.x, y: l.y, z: l.z }; }),
            stanze: questa.guida ? piccoli.stanze.filter(function (s) { return s.spoiler <= c.spoiler(); }) : stanzeNote(), meta: questa.a, nomeMeta: questa.luogo || '' } });
      }).catch(function (e) {
        if (n !== numero) return;
        inCorso = false; risposta = null; fallito(e && e.message || e);
        scrivi(); disegna();
      });
    }
    function fallito(perche) {
      guasto = 'Il calcolo della strada non è riuscito: riprovate fra poco.';
      if (window.console) console.warn('come ci arrivo', String(perche));
    }
    var centrare = false, cercoMeta = false;
    function verso(chiave) {
      risposta = null; tappaScelta = -1; guasto = ''; centrare = true;
      var n = ++numero;                    // una meta scelta dopo vale di piu', anche se questa arriva piu' tardi
      meta = null; cercoMeta = true;
      // il velo risponde «coperto» finche' non ha letto la carta esplorata: prima di chiederglielo si aspetta (revisione, 1).
      // Le mete della guida non lo guardano
      Promise.resolve(chiave.indexOf('guida:') === 0 ? true : c.velo()).then(function (letto) {
        if (!letto) throw new Error('la carta esplorata');
        return metaDi(chiave);
      }).then(function (m) {
        if (n !== numero) return;
        cercoMeta = false;
        if (!m || m.negata) {
          disegna();
          guasto = m ? m.negata : 'Di questa meta non si può ancora dire la strada.';
          scrivi();
          return;
        }
        meta = m;
        chiedi();
      }).catch(function (e) {
        if (n !== numero) return;
        cercoMeta = false; guasto = 'Il sito non risponde: riprovate fra poco.'; scrivi();
        if (window.console) console.warn('come ci arrivo', String(e && e.message || e));
      });
      c.apri(); scrivi();
    }
    function togli() {
      numero++; meta = null; risposta = null; inCorso = cercoMeta = false; guasto = ''; domanda = '';
      clearTimeout(attesa); attesa = 0;
      disegna(); scrivi();
    }

    // dal vivo: la compagnia si e' mossa (o la persona, con l'ora)
    function vivo() {
      if (!meta || inCorso) { if (!meta && !el('pannello-strada').hidden) scriviDa(); return; }
      var da = daDove(), p = meta.persona && !meta.passo ? c.perNumero[meta.persona] : null, q = p && !meta.bottega ? c.dove(p) : null;
      var mossa = !partenza || da.x !== partenza.x || da.y !== partenza.y || da.z !== partenza.z;
      if (q && (q.x !== meta.x || q.y !== meta.y || q.z !== meta.z)) { meta = metaPersona(p); mossa = true; }
      if (!mossa || attesa) return;
      attesa = setTimeout(function () { attesa = 0; if (meta) chiedi(); }, Math.max(0, fattaIl + Math.max(RIFAI_DOPO, 4 * ((risposta && risposta.ms) || 0)) - Date.now()));
    }

    // --- sulla carta ------------------------------------------------------------------------------------------------
    function disegna() {
      strato.clearLayers();
      var p = risposta && risposta.passi;
      if (!meta || !p || p.length < 2) { if (c.mappa.hasLayer(strato)) c.mappa.removeLayer(strato); return; }
      if (!c.mappa.hasLayer(strato)) strato.addTo(c.mappa);
      var gp = U6.pixel(), lv = c.livello(), tratti = [], ora = null, terra = tratto(risposta);
      p.forEach(function (q, i) {
        if (q[2] !== lv) { ora = null; return; }
        var tipo = terra(i), prima = p[i - 1];
        if (ora && (prima[2] !== q[2] || Math.max(Math.abs(prima[0] - q[0]), Math.abs(prima[1] - q[1])) > 1)) ora = null;
        if (!ora || ora.tipo !== tipo) {
          var nuovo = { tipo: tipo, punti: ora ? [ora.punti[ora.punti.length - 1]] : [] };
          tratti.push(nuovo); ora = nuovo;
        }
        ora.punti.push([q[0], q[1]]);
      });
      [[4, null], [2, true]].forEach(function (passata) {
        tratti.forEach(function (t) {
          if (t.punti.length < 2) return;
          L.polyline(snellisci(t.punti).map(function (q) { return c.ll(q[0], q[1]); }), { renderer: c.renderer, interactive: false, className: 'via-tratto strada-tratto', opacity: 1,
            color: passata[1] ? COLORE[t.tipo] : CONTORNO, weight: passata[0] * gp, lineJoin: 'round', lineCap: passata[1] ? 'butt' : 'round',
            dashArray: passata[1] ? 4 * gp + ' ' + 3 * gp : null }).addTo(strato);
        });
      });
      // i numeri delle tappe (piu' tappe nella stessa casella: la prima), e l'arrivo
      var visti = {};
      (risposta.frasi || []).forEach(function (f, i) {
        if (f.z !== lv || visti[f.x + ',' + f.y] || (i === risposta.frasi.length - 1 && arriva())) return;
        visti[f.x + ',' + f.y] = true;
        L.marker(c.ll(f.x, f.y), { title: (i + 1) + '. ' + f.testo, keyboard: false, zIndexOffset: 600,
          icon: segno('segno-tappa' + (i === tappaScelta ? ' scelta' : ''), String(i + 1)) })
          .on('click', function () { scegli(i, false); }).addTo(strato);
      });
      if (arriva() && meta.z === lv) {
        L.marker(c.ll(meta.x, meta.y), { title: meta.nome, keyboard: false, zIndexOffset: 700, icon: segno('segno-tappa segno-arrivo', U6.tesseraHtml(614, 0.5)) })
          .on('click', function () { scegli(risposta.frasi.length - 1, false); }).addTo(strato);
      }
    }
    function arriva() { return !!risposta && (risposta.esito === 'piedi' || risposta.esito === 'nave'); }
    function segno(classi, dentro) { return L.divIcon({ className: classi, iconSize: null, html: '<span>' + dentro + '</span>' }); }
    // per terra o per acqua: lo dicono le frasi (fate rotta…), che finiscono alla casella della loro tappa
    function tratto(r) {
      var acqua = r.acqua || [];
      return function (i) { return acqua.some(function (a) { return i >= a[0] && i <= a[1]; }) ? 'acqua' : 'terra'; };
    }
    // i punti in fila sulla stessa direzione non servono
    function snellisci(p) {
      return p.filter(function (q, i) {
        var a = p[i - 1], b = p[i + 1];
        return !a || !b || q[0] - a[0] !== b[0] - q[0] || q[1] - a[1] !== b[1] - q[1];
      });
    }
    // la strada nella vista: il pezzo sul livello della carta o, se qui non passa, quello da cui si parte
    function inquadra() {
      var p = risposta && risposta.passi, lv = c.livello(), qui;
      if (!p || !p.length) return;
      qui = p.filter(function (q) { return q[2] === lv; });
      if (!qui.length) { lv = p[0][2]; qui = p.filter(function (q) { return q[2] === lv; }); }
      c.inquadra(lv, qui);
    }
    function scegli(i, porta) {
      var f = risposta && risposta.frasi[i];
      if (!f) return;
      tappaScelta = i;
      if (porta) c.vai(f.x, f.y, f.z, 5);
      disegna(); scrivi();
    }

    // --- il rotolo --------------------------------------------------------------------------------------------------
    function voceMeta(m) {
      return '<li><button type="button" class="vicino come-link" data-meta="' + esc(m.chiave) + '">' + figura(m) +
        '<span class="nome-vicino">' + esc(m.nome) + '</span><span class="dove-vicino">' + esc(m.sotto || '') + '</span></button></li>';
    }
    function scriviScelte() {
      var q = normalizza(domanda.trim()), h = '';
      if (q.length >= 2) {
        var trovate = cerca(q);
        h = trovate.length ? '<ul class="lista-vicini">' + trovate.map(voceMeta).join('') + '</ul>' :
          '<p class="nota-grigia">Nessuna meta con questo nome' + (c.spoiler() < 2 ? ', fra i luoghi della carta e le persone che conoscete.' : '.') + '</p>';
      } else {
        h = proposte().map(function (g) { return '<h3>' + esc(g[0]) + '</h3><ul class="lista-vicini">' + g[1].map(voceMeta).join('') + '</ul>'; }).join('');
        if (c.spoiler() === 0) h += '<p class="nota-grigia">Se non sapete dove andare, c\'è <a href="guida.php#perdete">«Quando vi perdete»</a>.</p>';
      }
      el('strada-scelte').innerHTML = h;
    }
    function scriviDa() {
      var da = daDove(), testo = da.ignota ? 'Non si sa ancora dov\'è la compagnia: si parte dalla sala del trono, dove comincia il gioco.' :
        c.attivo() ? 'Dalla compagnia, dov\'è adesso.' : 'Dall\'ultima posizione nota della compagnia.';
      if (el('strada-da').textContent !== testo) el('strada-da').textContent = testo;
    }
    function quanti(n) { return n === 1 ? 'un passo' : n.toLocaleString('it-IT') + ' passi'; }
    // che cosa dire della strada trovata, oltre alle tappe
    function avviso(r) {
      var tutto = c.spoiler() === 2;
      // sotto terra possono esserci altre vie (per Jhelom, dal Buco degli Eroi): con «Tutto» si provano, se no non si nominano
      if (r.esito === 'nave') return (tutto ? 'A piedi non ci si arriva' : meta.z === 0 ? 'Per le strade in superficie non ci si arriva a piedi' :
        'A piedi, per i passaggi che conoscete, non ci si arriva') + ': serve una barca. Le navi si comprano dai carpentieri navali; una scialuppa o una zattera bastano per i fiumi e per i tratti brevi.';
      if (r.esito === 'chiuso') {
        return (r.passi && r.passi.length > 1 ? 'La strada che conoscete finisce qui' : 'Da qui non si passa') + ': più avanti c\'è un passaggio che non avete ancora aperto. ' +
          'Può servire una chiave, una leva, una magia o un\'occhiata più attenta ai muri.' + (r.mare ? ' E ci vuole una barca.' : '');
      }
      if (r.esito === 'aria') {
        // portale e isolata li dice il calcolo (perAria); in mongolfiera si va solo all'aperto (U6UseCode::use_balloon: livelli 0 e 5)
        if (r.isolata && r.portale) return 'Da dove siete non si esce né a piedi né per mare: ' + (tutto ? 'ci vuole un portale, quello della Sfera delle Lune.' : 'serve un\'altra strada.');
        if (c.spoiler() > 0 && r.portale) return 'Né a piedi né per mare: ci si arriva solo con un portale' + (tutto ? ', quello della Sfera delle Lune.' : '.');
        if (c.spoiler() > 0 && (meta.z === 0 || meta.z === 5)) return 'Né a piedi né per mare: ci si arriva solo ' + (tutto ? 'in mongolfiera.' : 'dall\'aria.');
        return 'Né a piedi né per mare: per arrivarci serve un\'altra strada, che scoprirete giocando.';
      }
      return r.esito === 'niente' ? 'Da dove si trova la compagnia non si riesce a fare un passo.' : '';
    }
    function scrivi() {
      var p = el('pannello-strada'), e = el('strada-esito'), scelta = el('strada-scelta');
      if (p.hidden) return;
      scriviDa();
      scelta.hidden = !!meta || cercoMeta;
      p.classList.toggle('con-strada', !!meta);     // sul telefono il rotolo si abbassa, e la strada si vede sopra
      if (!meta) scriviScelte();
      var h = '';
      if (guasto) h += '<p class="avviso-strada">' + esc(guasto) + '</p>';
      if (cercoMeta) h += '<p class="nota-grigia">Cerco la strada…</p>';
      if (meta) {
        h += '<div class="meta-strada">' + figura(meta) + '<h3>' + esc(meta.nome) + '</h3></div>' + (meta.sotto ? '<p class="nota-grigia">' + esc(U6.maiuscola(meta.sotto)) + '</p>' : '');
        if (!risposta && inCorso) h += '<p class="nota-grigia">Cerco la strada…</p>';
        if (risposta) h += htmlRisposta(risposta);
        h += '<p class="azioni-strada">' + (risposta && risposta.passi && risposta.passi.length > 1 ? '<button type="button" data-strada="inquadra">Tutta la strada</button> ' : '') +
          '<button type="button" data-strada="togli">Un\'altra meta</button></p>';
      }
      if (e.dataset.html === h) return;
      var fuoco = e.contains(document.activeElement) ? document.activeElement : null, dove = fuoco && (fuoco.getAttribute('data-tappa') || fuoco.getAttribute('data-strada'));
      e.dataset.html = h;
      e.innerHTML = h;
      if (dove) { var f = e.querySelector('[data-tappa="' + dove + '"], [data-strada="' + dove + '"]') || e.querySelector('button'); if (f) f.focus(); }
    }
    function htmlRisposta(r) {
      var n = (r.passi || []).length - 1, a = avviso(r), h = '', persona = meta.persona && !meta.bottega ? c.perNumero[meta.persona] : null;
      if (arriva() && n <= (meta.persona ? 2 : 1)) return '<p class="esito-strada">Eccovi: la compagnia è già qui.</p>';
      if (arriva()) h += '<p class="esito-strada">' + esc(U6.maiuscola(quanti(n))) + (r.esito === 'piedi' ? ' a piedi.' : ', un po\' a piedi e un po\' in barca.') + '</p>';
      if (a) h += '<p class="avviso-strada">' + esc(a) + '</p>';
      if (r.frasi && r.frasi.length) {
        h += '<ol class="tappe">' + r.frasi.map(function (f, i) {
          return '<li' + (i === tappaScelta ? ' class="scelta"' : '') + '><button type="button" class="come-link" data-tappa="' + i + '">' + esc(f.testo) + '</button></li>';
        }).join('') + '</ol>';
      }
      if (arriva()) {
        h += '<p class="arrivo-strada">' + esc('Eccovi ' + meta.a + '.' + (meta.chiusa ? ' A quest\'ora è chiusa: ' + meta.stato.replace(/^chiusa,? ?/, '') + '.' :
          persona ? ' ' + persona.nome + ' si sposta con le ore: la strada porta dove sta adesso.' : '')) + '</p>';
      }
      return h;
    }
    function mostra(nuova) {
      disegna(); scrivi();
      if (nuova && centrare) {
        centrare = false;
        inquadra();
        c.annuncia(risposta ? (arriva() ? 'Strada trovata: ' + quanti(risposta.passi.length - 1) + ', ' + risposta.frasi.length + ' tappe.' : avviso(risposta)) : 'Strada non trovata.');
      }
    }
    // il rotolo si apre: le proposte vogliono botteghe, conoscenze e i passi del momento
    function pannello() {
      scrivi();
      var attese = [dati(), c.caricaBotteghe()];
      if (!passi || Date.now() - passiIl > 60000) {
        passiIl = Date.now();
        attese.push(U6.api('smarriti').then(function (r) { passi = r && !r.errore ? r : null; }, function () { passi = null; }));
      }
      attese.forEach(function (a) { a.then(function () { if (!meta) scrivi(); }, function () { /* restano le altre */ }); });
    }
    el('strada-cerca').addEventListener('input', function () { domanda = this.value; scriviScelte(); });
    el('strada-cerca').addEventListener('keydown', function (e) {
      if (e.key === 'Enter') { e.preventDefault(); var b = el('strada-scelte').querySelector('[data-meta]'); if (b && domanda.trim().length >= 2) b.click(); }
    });
    el('pannello-strada').addEventListener('click', function (e) {
      var b = e.target.closest('[data-meta], [data-tappa], [data-strada]');
      if (!b) return;
      if (b.hasAttribute('data-meta')) { verso(b.getAttribute('data-meta')); el('strada-esito').focus({ preventScroll: true }); }
      else if (b.hasAttribute('data-tappa')) scegli(+b.getAttribute('data-tappa'), true);
      else if (b.getAttribute('data-strada') === 'togli') { el('strada-cerca').value = ''; togli(); el('strada-cerca').focus(); }
      else if (b.getAttribute('data-strada') === 'inquadra') inquadra();
    });
    c.mappa.getContainer().addEventListener('click', function (e) {
      var b = e.target.closest('[data-strada-verso]');
      if (b) { e.preventDefault(); c.mappa.closePopup(); verso(b.getAttribute('data-strada-verso')); }
    });
    document.addEventListener('u6:spoiler', function () {
      passi = null; firmaNomi = '';
      if (meta) verso(meta.chiave); else if (!el('pannello-strada').hidden) pannello();
      rifai();
    });
    function pulsante(tipo, chiave) {
      if (tipo === 'png' && !conosco(c.perNumero[+chiave])) return '';
      return '<p><button type="button" class="come-link" data-strada-verso="' + esc(tipo + ':' + chiave) + '">Come ci arrivo</button></p>';
    }

    // --- le porte (il disegno dello strato su canvas) e i nomi ----------------------------------------------------------
    // la punta sta fuori dalla porta, nella casella della strada, e guarda dentro: cinque pixel per tre, col contorno.
    // Da ZOOM_NOMI in su la porta ha anche una cornice d'oro
    function porte(tela, coords) {
      var z = coords.z;
      if (z < ZOOM_PORTE) return;
      var d = window.devicePixelRatio || 1, cella = Math.pow(2, z) / 4, n = 256 / cella, x0 = coords.x * n, y0 = coords.y * n, ctx = tela.getContext('2d');
      var s = cella * d, u = Math.max(1, Math.round(s / 10)), filo = Math.max(1, Math.round(s / 16)), lv = c.livello();
      piccoli.porte.forEach(function (p) {
        if (p[2] !== lv || p[0] < x0 - 2 || p[0] > x0 + n + 1 || p[1] < y0 - 2 || p[1] > y0 + n + 1 || c.velata(p[0], p[1], p[2])) return;
        var v = versoFuori(p), cx = Math.round((p[0] + 0.5 - x0) * s + v[0] * (s / 2 + 3 * u)), cy = Math.round((p[1] + 0.5 - y0) * s + v[1] * (s / 2 + 3 * u));
        if (z >= ZOOM_NOMI) {
          var px = Math.round((p[0] - x0) * s), py = Math.round((p[1] - y0) * s), lato = Math.round(s);
          [[filo, CONTORNO], [0, ORO]].forEach(function (q) {
            var g = q[0], l = lato + 2 * g; ctx.fillStyle = q[1];
            ctx.fillRect(px - g, py - g, l, filo); ctx.fillRect(px - g, py + lato + g - filo, l, filo);
            ctx.fillRect(px - g, py - g, filo, l); ctx.fillRect(px + lato + g - filo, py - g, filo, l);
          });
        }
        function riga(k, mezza, g, colore) {    // la riga k della punta (0 la base, 2 la cima verso la porta)
          var lungo = (2 * mezza + 1) * u + 2 * g, a = -(mezza * u) - Math.floor(u / 2) - g, b = (1 - k) * u - Math.floor(u / 2) - g, spesso = u + 2 * g;
          ctx.fillStyle = colore;
          if (v[1]) ctx.fillRect(cx + a, cy + (v[1] > 0 ? b : -b - spesso), lungo, spesso);
          else ctx.fillRect(cx + (v[0] > 0 ? b : -b - spesso), cy + a, spesso, lungo);
        }
        [[u, CONTORNO], [0, ORO]].forEach(function (q) { for (var k = 0; k < 3; k++) riga(k, 2 - k, q[0], q[1]); });
      });
    }
    // porte: [x, y, z, verso, ingresso]; verso 0: si attraversa da nord a sud, 1: da ovest a est
    function versoFuori(p) { var s = p[4] === 1 ? -1 : 1; return p[3] ? [s, 0] : [0, s]; }

    // un nome lungo su due righe, divise dove vengono piu' uguali
    function aCapo(t) {
      var migliore = '';
      if (t.length <= 14) return esc(t);
      t.replace(/ /g, function (_, i) {
        var d = Math.max(i, t.length - i - 1);
        if (!migliore || d < Math.max(migliore[0].length, migliore[1].length)) migliore = [t.slice(0, i), t.slice(i + 1)];
        return _;
      });
      return migliore ? esc(migliore[0]) + '<br>' + esc(migliore[1]) : esc(t);
    }
    // l'orario in due parole: «fino alle 18», «apre alle 9», «sempre aperta»
    function inBreve(stato) {
      return stato.replace(/^aperta, non chiude mai/, 'sempre aperta').replace(/^aperta, chiude /, 'fino ').replace(/^chiusa, /, '');
    }
    // due nomi che si toccano: il secondo scende sotto il primo, e se dovrebbe scendere troppo non si scrive
    function sfalsa() {
      var messi = [], e = c.mappa.getPane('markerPane').querySelectorAll('.insegna-porta .testo-insegna, .insegna-stanza .testo-insegna');
      Array.prototype.forEach.call(e, function (n) {
        n.style.marginTop = ''; n.style.visibility = '';
        var r = n.getBoundingClientRect(), giu = 0;
        messi.forEach(function (m) {
          if (r.left < m.right && r.right > m.left && r.top + giu < m.bottom && r.bottom + giu > m.top) giu = Math.ceil(m.bottom - r.top);
        });
        if (giu > r.height) { n.style.visibility = 'hidden'; return; }
        if (giu) n.style.marginTop = giu + 'px';
        messi.push({ left: r.left, right: r.right, top: r.top + giu, bottom: r.bottom + giu });
      });
    }

    // le insegne delle botteghe, sul pavimento sotto il banco (cosi' si vede di quale casa sono), e i nomi delle stanze: si
    // rifanno se cambia qualcosa
    function rifai() {
      var z = c.mappa.getZoom(), lv = c.livello(), si = c.acceso() && z >= ZOOM_PORTE;
      if (!si) {
        if (firmaNomi) { firmaNomi = ''; nomi.clearLayers(); }
        if (c.mappa.hasLayer(nomi)) c.mappa.removeLayer(nomi);
        return;
      }
      if (!piccoli.porte.length) { dati().then(function () { if (piccoli.porte.length) { c.ridisegna(); rifai(); } }); return; }
      if (z < ZOOM_NOMI) { firmaNomi = ''; nomi.clearLayers(); return; }
      if (!c.botteghePronte()) { c.caricaBotteghe().then(rifai); return; }
      var cella = Math.pow(2, z) / 4, segni = [];
      var perPorta = {};
      c.botteghe().forEach(function (b) {
        var v = c.bottega(b), d = piccoli.botteghe[b.png] && piccoli.botteghe[b.png][0];
        if (!v || !d || d[2] !== lv || c.velata(d[0], d[1], d[2])) return;
        // chi viaggia (gli zingari) ha la porta solo dove sta adesso
        if (v.viaggia && Math.max(Math.abs(v.dove.x - d[0]), Math.abs(v.dove.y - d[1])) > 24) return;
        var k = d.join(',');
        (perPorta[k] = perPorta[k] || { d: d, voci: [] }).voci.push(v);
      });
      Object.keys(perPorta).sort().forEach(function (k) {
        var s = perPorta[k], b = (s.voci[0].b.banco || []).filter(function (x) { return x.z === lv && Math.max(Math.abs(x.x - s.d[0]), Math.abs(x.y - s.d[1])) <= 12; })[0];
        segni.push({ x: b ? b.x : s.d[0], y: b ? b.y : s.d[1], classi: 'insegna-porta', b: s.voci[0].b,
          html: s.voci.map(function (v) { return '<span class="nome-insegna">' + aCapo(v.insegna) + '</span>' + (v.stato ? '<span class="ore-insegna' + (v.chiusa ? ' chiusa' : '') + '">' + esc(inBreve(v.stato)) + '</span>' : ''); }).join('') });
      });
      stanzeNote().forEach(function (s) {
        var r = s.riquadro;
        if (s.punto[2] !== lv) return;
        segni.push({ x: (r[0] + r[2]) / 2, y: (r[1] + r[3]) / 2, classi: 'insegna-stanza', html: '<span class="nome-insegna">' + aCapo(s.nome) + '</span>', stanza: s });
      });
      var firma = [lv, z, U6.pixel(), window.devicePixelRatio].concat(segni.map(function (s) { return s.x + ',' + s.y + s.html; })).join('|');
      if (firma === firmaNomi) return;
      firmaNomi = firma;
      nomi.clearLayers();
      segni.forEach(function (s) {
        var m = L.marker(c.ll(s.x, s.y), { interactive: !!s.b, keyboard: false, zIndexOffset: s.b ? -400 : -600,
          icon: L.divIcon({ className: s.classi, iconSize: [0, 0], html: '<span class="testo-insegna" style="--cella:' + cella + 'px">' + s.html + '</span>' }) });
        if (s.b) m.bindPopup(function () { return c.popupBottega(s.b); });
        m.addTo(nomi);
      });
      if (!c.mappa.hasLayer(nomi)) nomi.addTo(c.mappa);
      sfalsa();
    }

    // i dati del velo sono arrivati o cambiati: le mete proposte si rifanno, se nessuno ci sta sopra
    function velo() { if (!meta && !cercoMeta && !el('strada-scelte').contains(document.activeElement)) scrivi(); }
    return { pulsante: pulsante, verso: verso, velo: velo, rifai: rifai, vivo: vivo, livello: function () { disegna(); rifai(); }, pannello: pannello, porte: porte, preferenze: function () { firmaNomi = ''; disegna(); rifai(); } };
  }

  U6.Strade = { avvia: avvia, ZOOM_PORTE: ZOOM_PORTE };
}());
