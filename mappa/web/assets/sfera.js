/* La Sfera delle Lune spiegata (PROGETTO_F5.md 6.2, proposta 6, con le correzioni di studio/critica_meccaniche.md,
   proposta 6). Contratto F5.4 (agente ASTRONOMO), caricato da index.php dopo comune.js:
     U6.Sfera.disponibile(vivo)  -> true se Lord British ha spiegato la Sfera (bit 0x20 dei suoi flag di dialogo)
     U6.Sfera.griglia(el, vivo)  -> dentro el la griglia delle caselle intorno all'Avatar con la meta del portale rosso
                                    che la Sfera apre in ognuna, l'elenco delle mete e le condizioni
   e, in piu', caselle() (le trenta caselle, pure) e META (la tabella delle mete).
   I calcoli sono quelli del motore, portati riga per riga dal C++ di Nuvie della nostra ScummVM (N: =
   scummvm-it/engines/ultima/nuvie/; numeri di riga del 30/09/2026, che le patch spostano: il nome resta):
   - U6UseCode::use_orb (N:usecode/u6_usecode.cpp:1089-1163): la Sfera deve essere nella compagnia
     (party->has_obj(87)); Lord British deve averla spiegata: (lord_british->get_talk_flags() &
     U6_LORD_BRITISH_ORB_CHECK_FLAG) con l'attore 5 e il flag 0x20 (N:usecode/u6_usecode.h:34 e 38), se no «Non
     capite come usarlo»; poi «Dove:» e la casella scelta:
       px = 3 + ox - x;  py = 2 + oy - y;                       uint8: fuori a sinistra o in alto diventano 250 e piu'
       if (px > 5 || py > 4 || un attore li' || !map->is_passable(ox, oy, oz)) "Failed."
       position = px + py * 5;
       if (position >= 12 && position <= 14) position = 0;     «The three middle positions go noware»
     la griglia e' quindi di 6 colonne (da 3 a ovest a 2 a est) per 5 righe (da 2 a nord a 2 a sud); la colonna 5 di
     una riga da' lo stesso numero della colonna 0 della riga dopo (5, 10, 15, 20); la casella dell'Avatar e' la 13
     ed e' occupata (un attore: «Failed.»);
   - U6UseCode::enter_moongate (u6_usecode.cpp:2668-2742): il portale rosso di qualita' 0, 12, 13 e 14 lascia dove
     si e' (2699-2704: solo 1-11 e 15-25 leggono la tabella); ci vuole la Sfera nella compagnia («Avete dimenticato
     la Sfera delle Lune!»), la modalita' di gruppo (2682-2686) e niente veicolo (2677). Il modo
     combattimento, che puo' fermare sui portali lunari (lune.js), coi portali rossi non conta;
   - red_moongate_tbl (u6_usecode.cpp:92-124), la stessa di mappa/cronista.py PORTALI_ROSSI (che salta le voci a
     zero). I nomi delle mete li ho dati guardando la carta intorno a ogni punto (tutti cerchi di pietre): i santuari
     e le citta' come in dati/luoghi.json; le citta' «presso» (il cerchio sta fuori dalle mura) o con la direzione.
   Il banco di prova che confronta caselle() col C++ compilato e' in scratchpad f54/astronomo/banco. */
(function () {
  'use strict';

  var U6 = window.U6 = window.U6 || {};

  var LORD_BRITISH = 5, BIT_SFERA = 0x20;

  // red_moongate_tbl, con il nome della meta; z 5 e' la Terra dei Gargoyle, z 1 il livello del Santuario della
  // Spiritualita'. tessera: la runa del santuario di una virtu' (872-879), dove c'e'
  var META = [
    null,
    { x: 0x383, y: 0x1f3, z: 0, nome: 'presso Moonglow' },
    { x: 0x3a7, y: 0x106, z: 0, nome: "Santuario dell'Onestà", tessera: 872 },
    { x: 0x1b3, y: 0x18b, z: 0, nome: 'a est di Britain' },
    { x: 0x1f7, y: 0x166, z: 0, nome: 'Santuario della Compassione', tessera: 873 },
    { x: 0x93, y: 0x373, z: 0, nome: 'presso Jhelom' },
    { x: 0x397, y: 0x3a6, z: 0, nome: "Santuario dell'Umiltà", tessera: 879 },
    { x: 0x44, y: 0x2d, z: 5, nome: 'Santuario del Controllo' },
    { x: 0x133, y: 0x160, z: 0, nome: 'il castello di Lord British' },
    { x: 0xbc, y: 0x2d, z: 5, nome: 'Santuario della Passione' },
    { x: 0x9f, y: 0x3ae, z: 0, nome: 'Santuario del Valore', tessera: 874 },
    { x: 0x2e3, y: 0x2bb, z: 0, nome: 'New Magincia' },
    null, null, null,
    { x: 0xe3, y: 0x83, z: 0, nome: 'a nord di Yew' },
    { x: 0x17, y: 0x16, z: 1, nome: 'Santuario della Spiritualità', tessera: 878 },
    { x: 0x80, y: 0x56, z: 5, nome: 'presso il Tempio dei Re' },
    { x: 0x6c, y: 0xdd, z: 5, nome: 'Santuario della Diligenza' },
    { x: 0x39b, y: 0x36c, z: 0, nome: 'presso il Codex' },
    { x: 0x127, y: 0x26, z: 0, nome: 'Santuario della Giustizia', tessera: 875 },
    { x: 0x4b, y: 0x1fb, z: 0, nome: 'Skara Brae' },
    { x: 0x147, y: 0x336, z: 0, nome: "Santuario dell'Onore", tessera: 877 },
    { x: 0x183, y: 0x313, z: 0, nome: 'a sud di Trinsic' },
    { x: 0x33f, y: 0xa6, z: 0, nome: 'Santuario del Sacrificio', tessera: 876 },
    { x: 0x29b, y: 0x43, z: 0, nome: 'a est di Minoc' }
  ];

  // Il numero del portale che la Sfera apre a (dx, dy) dall'Avatar (use_orb), -1 se la casella e' fuori ("Failed.")
  function posizione(dx, dy) {
    var px = (3 + dx) & 0xff, py = (2 + dy) & 0xff;
    if (px > 5 || py > 4) return -1;
    var p = px + py * 5;
    if (p >= 12 && p <= 14) p = 0;
    return p;
  }

  // la meta del portale di qualita' q (enter_moongate): null se lascia dove si e'
  function meta(q) {
    if ((q > 0 && q < 12) || (q > 14 && q < 26)) return META[q];
    return null;
  }

  // Le trenta caselle, dall'angolo a nord-ovest, riga per riga: { dx, dy, posizione, meta, avatar }
  function caselle() {
    var r = [], dx, dy, p;
    for (dy = -2; dy <= 2; dy++) {
      for (dx = -3; dx <= 2; dx++) {
        p = posizione(dx, dy);
        r.push({ dx: dx, dy: dy, posizione: p, meta: meta(p), avatar: dx === 0 && dy === 0 });
      }
    }
    return r;
  }

  function statoDi(vivo) {
    if (!vivo) return null;
    return vivo.stato && typeof vivo.stato === 'object' ? vivo.stato : vivo;
  }

  // i flag di dialogo come li scrive ScummVM (misc/live_state.cpp): 256 byte in
  // esadecimale, due cifre per attore; accettato anche un elenco di numeri. api.php?azione=vivo oggi toglie 'flag':
  // in quel caso vale il campo 'sfera' (vero o falso) se l'API lo mette, se no la Sfera non risulta
  function flagDi(st, n) {
    var f = st && st.flag;
    if (typeof f === 'string' && f.length >= 2 * n + 2 && /^[0-9a-fA-F]+$/.test(f.slice(2 * n, 2 * n + 2))) return parseInt(f.substr(2 * n, 2), 16);
    if (Array.isArray(f) && f.length > n && isFinite(f[n])) return +f[n];
    return null;
  }

  function disponibile(vivo) {
    var st = statoDi(vivo);
    if (!st) return false;
    var f = flagDi(st, LORD_BRITISH);
    if (f !== null) return (f & BIT_SFERA) !== 0;
    return st.sfera === true || st.sfera === 1;
  }

  // --- la griglia ----------------------------------------------------------------------------------------------
  function esc(s) { return U6.esc ? U6.esc(s) : String(s == null ? '' : s).replace(/[&<>"']/g, function (c) { return '&#' + c.charCodeAt(0) + ';'; }); }
  function tessera(n, scala, titolo) { return U6.tesseraHtml ? U6.tesseraHtml(n, scala, titolo) : ''; }
  function livello() { return typeof U6.spoiler === 'function' ? U6.spoiler() : 1; }

  // una meta si nomina secondo il livello di spoiler: «Nessuno» nessuna; «Prudente» non quelle della Terra dei
  // Gargoyle (dirle svelerebbe che esiste); «Tutto» tutte
  function visibile(m, liv) { return m && (liv >= 2 || (liv === 1 && m.z !== 5)); }

  function passi(n, verso) { return n + ' a ' + verso; }
  function scarto(dx, dy) {
    var p = [];
    if (dy) p.push(passi(Math.abs(dy), dy < 0 ? 'nord' : 'sud'));
    if (dx) p.push(passi(Math.abs(dx), dx < 0 ? 'ovest' : 'est'));
    return p.join(', ') || 'sull’Avatar';
  }

  var pannelli = [];
  function registro(el) {
    for (var i = 0; i < pannelli.length; i++) if (pannelli[i].el === el) return pannelli[i];
    var r = { el: el, vivo: null, scelta: null, fuoco: 0 };
    pannelli.push(r);
    return r;
  }

  // il rotolo stretto, meno di 112 pixel di gioco (la scala 3x sul telefono): data-stretto sulla radice, e
  // astronomo.css mette il testo delle voci sotto il numero e la tessera invece che accanto
  function misura(el) {
    var radice = el.querySelector('.astro');
    if (!radice) return;
    var px = parseFloat(getComputedStyle(document.documentElement).getPropertyValue('--px')) || 2;
    radice.toggleAttribute('data-stretto', el.clientWidth > 0 && el.clientWidth / px < 112);
  }
  function osserva(r) {
    if (r.osservatore || typeof ResizeObserver !== 'function') return;
    r.osservatore = new ResizeObserver(function () { misura(r.el); });
    r.osservatore.observe(r.el);
  }

  function disegna(r) {
    var el = r.el, st = statoDi(r.vivo), liv = livello(), tutte = caselle();
    var x0 = st && isFinite(st.x) ? +st.x : null, y0 = st && isFinite(st.y) ? +st.y : null, z0 = st ? +st.z || 0 : 0;
    // i numeri delle mete, nell'ordine in cui si leggono le caselle: due caselle con la stessa meta hanno lo stesso
    var numeri = {}, elenco = [];
    tutte.forEach(function (c) {
      if (c.avatar || !c.meta) return;
      if (!numeri[c.posizione]) { numeri[c.posizione] = elenco.length + 1; elenco.push({ posizione: c.posizione, meta: c.meta, caselle: [] }); }
      elenco[numeri[c.posizione] - 1].caselle.push(c);
    });
    var descrivi = function (c) {
      if (c.avatar) return 'La casella dell’Avatar: la Sfera non apre un portale su chi c’è («Fallito»).';
      if (!c.meta) return scarto(c.dx, c.dy) + ': un portale rosso che lascia dove si è.';
      return scarto(c.dx, c.dy) + ': ' + (visibile(c.meta, liv) ? c.meta.nome : 'meta ' + numeri[c.posizione] +
        (liv === 0 ? ', che lo spoiler «Nessuno» non dice' : ', un luogo che si vede con lo spoiler «Tutto»')) + '.';
    };
    var celle = tutte.map(function (c, i) {
      var tab = i === r.fuoco ? '0' : '-1', scelta = r.scelta === i;
      var testo = descrivi(c), dentro;
      if (c.avatar) dentro = tessera(1785, 1);
      else if (!c.meta) dentro = '<span class="sfera-vuota" aria-hidden="true">-</span>';
      else dentro = '<span class="sfera-numero" aria-hidden="true">' + numeri[c.posizione] + '</span>';
      return '<button type="button" class="sfera-casella' + (c.avatar ? ' sfera-avatar' : !c.meta ? ' sfera-nessuna' : '') + '"' +
        ' data-i="' + i + '" tabindex="' + tab + '" aria-pressed="' + scelta + '" title="' + esc(testo) + '">' + dentro +
        '<span class="nascosto">' + esc(testo) + '</span></button>';
    }).join('');

    var dettaglio = '';
    if (r.scelta !== null) {
      var c = tutte[r.scelta];
      dettaglio = '<p>' + esc(descrivi(c)) + '</p>';
      if (x0 !== null && !c.avatar) dettaglio += '<p class="spento">La casella da scegliere al «Dove:»: ' + (x0 + c.dx) + ', ' + (y0 + c.dy) + '.</p>';
      if (c.meta && visibile(c.meta, liv)) {
        var t = U6.Sestante ? U6.Sestante.testo(c.meta.x, c.meta.y, c.meta.z) : null;
        dettaglio += '<p><button type="button" class="come-link sfera-mostra" data-x="' + c.meta.x + '" data-y="' + c.meta.y + '" data-z="' +
          c.meta.z + '" data-nome="' + esc(c.meta.nome) + '">Mostra la meta sulla carta</button>' + (t ? ' <span class="spento">(' + esc(t) + ')</span>' : '') + '</p>';
      }
    }

    var voci = elenco.map(function (e, i) {
      var nome = visibile(e.meta, liv) ? e.meta.nome : (liv === 0 ? 'meta nascosta' : 'un luogo lontano');
      var dove = e.caselle.map(function (c) { return scarto(c.dx, c.dy); }).join(' oppure ');
      return '<li class="sfera-meta"><span class="sfera-meta-numero">' + (i + 1) + '</span>' +
        '<span class="sfera-meta-segno">' + (visibile(e.meta, liv) && e.meta.tessera ? tessera(e.meta.tessera, 1) : tessera(603, 1)) + '</span>' +
        '<span class="sfera-meta-testo"><span class="sfera-meta-nome">' + esc(nome) + '</span> <span class="sfera-meta-dove">' + esc(dove) + '</span></span></li>';
    }).join('');

    var avvisi = [];
    if (!disponibile(r.vivo)) avvisi.push('Lord British non vi ha ancora spiegato la Sfera: finché non gliene chiedete, il gioco risponde «Non riuscite a capire come si usa».');
    if (st && +st.solitario === 1) avvisi.push('Siete in modalità solitaria: il portale rosso si apre, ma ci si entra solo con la compagnia riunita.');
    if (st && +st.veicolo) avvisi.push('Da un veicolo non si entra nei portali.');

    el.innerHTML = '<div class="astro sfera" data-spoiler="' + liv + '">' +
      '<p class="sfera-dove">' + (x0 !== null ? 'Intorno all’Avatar, a ' + x0 + ', ' + y0 + (z0 ? ' (livello ' + z0 + ')' : '') +
        (st && U6.Sestante && U6.Sestante.testo(x0, y0, z0) ? ' <span class="spento">' + esc(U6.Sestante.testo(x0, y0, z0)) + '</span>' : '') :
        'Le caselle intorno all’Avatar') + '</p>' +
      // la griglia scorre da sola dove il rotolo e' piu' stretto dei suoi 125 pixel di gioco (la scala 3x sul telefono)
      '<div class="sfera-griglia-riquadro"><div class="sfera-griglia" role="group" aria-label="Le caselle intorno all’Avatar, da nord-ovest: frecce per spostarsi, Invio per scegliere">' +
      celle + '</div></div>' +
      '<div class="sfera-dettaglio" aria-live="polite">' + dettaglio + '</div>' +
      avvisi.map(function (a) { return '<p class="sfera-avviso">' + esc(a) + '</p>'; }).join('') +
      '<h3 class="sfera-titoletto">Le mete</h3><ol class="sfera-mete">' + voci + '</ol>' +
      '<p class="nota-grigia">Usate la Sfera e, al «Dove:», scegliete una casella libera e percorribile: il portale rosso si apre lì e ' +
      'porta sempre alla stessa meta, da qualunque punto di Britannia. Le caselle col trattino aprono un portale che lascia dove si è. ' +
      'Si entra con la compagnia riunita, e con la Sfera nello zaino di un compagno.</p>' +
      '<p class="nota-grigia sfera-spoiler">' + (liv === 0 ? 'Spoiler «Nessuno»: le mete non si nominano.' :
        liv === 1 ? 'Spoiler «Prudente»: non si nominano le mete della Terra dei Gargoyle.' : 'Spoiler «Tutto».') +
      ' <button type="button" class="come-link" data-apri-preferenze>Si cambia nelle Preferenze</button></p>' +
      '</div>';
    misura(el);
  }

  // «mostralo sulla carta»: lo si chiede alla Mappa con l'evento u6:mostra-luogo su document (detail { x, y, z, nome,
  // da }), che app.js ascolta. Fuori dalla Mappa (nessun #mappa nella pagina), se nessuno annulla l'evento, si apre la
  // Mappa su quel punto (index.php#livello/zoom/x/y, che app.js legge all'avvio)
  function mostra(d) {
    var ev = new CustomEvent('u6:mostra-luogo', { detail: d, cancelable: true });
    document.dispatchEvent(ev);
    if (ev.defaultPrevented || document.getElementById('mappa')) return;
    location.assign('index.php#' + d.z + '/6/' + d.x + '/' + d.y);
  }

  function agganciaEventi(r) {
    var el = r.el;
    if (el.__u6sfera) return;
    el.__u6sfera = true;
    el.addEventListener('click', function (e) {
      var b = e.target.closest('.sfera-casella');
      if (b) {
        var i = +b.dataset.i;
        r.scelta = r.scelta === i ? null : i;
        r.fuoco = i;
        disegna(r);
        var n = el.querySelector('.sfera-casella[data-i="' + i + '"]');
        if (n) n.focus();
        return;
      }
      var m = e.target.closest('.sfera-mostra');
      if (m) {
        mostra({ x: +m.dataset.x, y: +m.dataset.y, z: +m.dataset.z, nome: m.dataset.nome, da: 'sfera' });
      }
    });
    // un solo punto di tabulazione per la griglia: le frecce spostano il fuoco fra le caselle
    el.addEventListener('keydown', function (e) {
      var b = e.target.closest && e.target.closest('.sfera-casella');
      if (!b) return;
      var i = +b.dataset.i, c = i % 6, riga = Math.floor(i / 6), n = i;
      if (e.key === 'ArrowLeft') n = riga * 6 + Math.max(0, c - 1);
      else if (e.key === 'ArrowRight') n = riga * 6 + Math.min(5, c + 1);
      else if (e.key === 'ArrowUp') n = Math.max(0, riga - 1) * 6 + c;
      else if (e.key === 'ArrowDown') n = Math.min(4, riga + 1) * 6 + c;
      else if (e.key === 'Home') n = riga * 6;
      else if (e.key === 'End') n = riga * 6 + 5;
      else return;
      e.preventDefault();
      if (n === i) return;
      b.tabIndex = -1;
      r.fuoco = n;
      var nb = el.querySelector('.sfera-casella[data-i="' + n + '"]');
      if (nb) { nb.tabIndex = 0; nb.focus(); }
    });
  }

  var ascolto = false;
  function ascolta() {
    if (ascolto || typeof document === 'undefined') return;
    ascolto = true;
    var tutti = function (vivo) {
      pannelli = pannelli.filter(function (r) { return r.el.isConnected; });
      pannelli.forEach(function (r) {
        if (vivo) {
          var a = statoDi(r.vivo), b = statoDi(vivo);
          r.vivo = vivo;
          // si ridisegna solo se cambia qualcosa che si vede (la posizione, le condizioni): il fuoco resta
          if (a && b && a.x === b.x && a.y === b.y && a.z === b.z && a.solitario === b.solitario && a.veicolo === b.veicolo &&
            a.combattimento === b.combattimento &&
            disponibile(a) === disponibile(b)) return;
        }
        if (!r.el.closest('[hidden]')) ridisegna(r);
      });
    };
    document.addEventListener('u6:vivo', function (e) { tutti(e.detail); });
    document.addEventListener('u6:spoiler', function () { tutti(null); });
  }

  // ridisegna tenendo il fuoco sulla casella dov'era
  function ridisegna(r) {
    var dentro = r.el.contains(document.activeElement) && document.activeElement.closest('.sfera-casella');
    disegna(r);
    if (dentro) {
      var n = r.el.querySelector('.sfera-casella[data-i="' + r.fuoco + '"]');
      if (n) n.focus();
    }
  }

  // La griglia della Sfera dentro el; vivo e' la risposta di api.php?azione=vivo ({attivo, stato}) o lo stato stesso.
  // Richiamarla con lo stesso el la aggiorna (tiene la casella scelta); da sola si aggiorna all'evento u6:vivo quando
  // l'Avatar si sposta, e al cambio del livello di spoiler.
  function griglia(el, vivo) {
    if (!el) return;
    var r = registro(el);
    if (vivo) r.vivo = vivo;
    agganciaEventi(r);
    ascolta();
    osserva(r);
    if (typeof U6.spoilerPronto === 'function') U6.spoilerPronto().then(function () { ridisegna(r); });
    else ridisegna(r);
  }

  U6.Sfera = { disponibile: disponibile, griglia: griglia, caselle: caselle, posizione: posizione, META: META };

  // il foglio del pannello, se la pagina non l'ha gia' messo (con la versione di questo script)
  if (typeof document !== 'undefined' && !document.querySelector('link[href*="css/pagine/astronomo.css"]')) {
    var sc = document.currentScript, v = sc && /[?&]v=([^&]+)/.exec(sc.src || ''), l = document.createElement('link');
    l.rel = 'stylesheet';
    l.href = 'assets/css/pagine/astronomo.css' + (v ? '?v=' + v[1] : '');
    document.head.appendChild(l);
  }
}());
