/* La mappa esplorata (F5.4; PROGETTO_F5.md 6.2, proposta 4; critica_meccaniche.md, 4): la carta velata di pergamena
   dove l'Avatar non e' mai stato, livello per livello.

   Da dove viene. Dalla presenza del calore della cronaca (api.php?azione=calore&metrica=presenza&z=<livello>): le zone
   di 8x8 caselle (i chunk della mappa originale, BLOCCO di telemetria.py) in cui la partita ha passato del tempo. Il
   cronista somma la presenza solo nella zona in cui sta l'Avatar a ogni campione (telemetria.py, presenza()): fra due
   campioni non traccia nessun tragitto, e dopo un caricamento, un portale o un teletrasporto conta solo dove si e'
   arrivati. La maschera quindi non chiede nulla di nuovo al cronista: e' gia' salvata, una riga per zona, e non si
   riscrive a ogni giro.
   Intorno alle zone visitate c'e' un orlo «intravisto» a retino, largo quanto si vede dal centro dello schermo di
   gioco: la finestra della mappa e' di 11x11 caselle nello stile originale (N:gui/widgets/map_window.cpp:163), cioe' 5
   caselle per parte.

   Lo spoiler (D19; COMPONENTI.md, «Livello di spoiler»; decisione del 30/09 che sostituisce il contratto F5.4):
     «Nessuno» (0)    il velo e' sempre acceso: non si spegne;
     «Prudente» (1)   di serie: il velo c'e' in «Mostra», parte spento e si accende a scelta; la scelta la ricorda il
                      browser (app.js, accesi.esplorata nella memoria della pagina);
     «Tutto» (2)      come Prudente: spento di serie, si accende a scelta (la scelta ricordata e' una sola per i due
                      livelli; con «Nessuno» resta da parte e torna quando si risale).
   Quando il velo e' acceso, sotto il velo pieno non si disegnano luoghi, personaggi e oggetti, e la ricerca non
   trova cio' che vi sta sotto, su qualunque livello (velata(x, y, z)); quando e' spento si vede e si trova tutto.
   Senza dati (cronaca assente o illeggibile, nessuna presenza, livello non ancora letto) il velo copre tutto il
   livello: un errore non mostra mai di piu'. I dati letti restano in memoria per la pagina, cosi' cambiando livello o
   ricreando lo strato non si rivede la carta tutta velata per un attimo.

   Il disegno: un GridLayer di Leaflet su canvas, a pixel dello schermo interi (tessere di 256 px CSS moltiplicate per
   la densita', che sbordano di un px sulla vicina: con le densita' frazionarie non restano fessure). Il velo e' la
   carta della pagina (--carta: la pergamena 31, o 8f a lume di candela), coi quadretti delle zone in --carta-2 (32 o
   8e) dallo zoom 3; l'orlo intravisto e' un retino a scacchi di un pixel di gioco (--px), allineato su tutto lo strato
   perche' le tessere combacino, dallo zoom 3 (piu' in basso 5 caselle sono meno di 10 px). Niente trasparenze ne'
   sfumature: solo colori della tavolozza. Il piano 'esplorata' (385) sta sopra oggetti (370) e personaggi (380), che
   nelle zone velate non si vedono, e sotto la via (390), i disegni (400), le etichette (590) e i segnaposto (600):
   l'Avatar dal vivo, le note e i disegni di chi guarda restano sopra.

   Interfaccia (per app.js):
     Lo spoiler, senza strato (s: 0, 1, 2; senza argomento U6.spoiler()):
     U6.Esplorata.obbligato(s)       true se il velo non si puo' spegnere (solo «Nessuno»): la casella resta spuntata
                                     e ferma
     U6.Esplorata.predefinito(s)     acceso o spento quando chi guarda non ha ancora scelto (true solo con «Nessuno»)
     U6.Esplorata.acceso(s, scelta)  se il velo va sulla carta: obbligato(s), altrimenti la scelta ricordata (true o
                                     false; null o undefined se non c'e': vale predefinito(s))
     U6.Esplorata.perche(s)          la frase sotto la casella (il perche' e cosa fa il velo a quel livello di spoiler)
     (app.js usa obbligato per fermare la casella, acceso con la sua scelta accesi.esplorata, di serie false come
     predefinito(1) e predefinito(2), e perche)

     Lo strato:
     var velo = U6.Esplorata.strato(L, mappa, {
       livello: 0,             // o z: il livello (0 superficie, 1-4 sotterranei, 5 Terra dei Gargoyle)
       partita: fissa,         // null/undefined: la piu' recente (e il dal vivo scopre), 0: tutte, n: quella; anche una
                               // funzione che la restituisce
       pane: 'esplorata', zIndex: 385
     });
     velo.addTo(mappa) / mappa.removeLayer(velo)   come ogni strato (si mette solo se acceso(...)); mentre e' sulla
                            carta rilegge da solo la cronaca ogni minuto (a pagina visibile) e scopre subito la zona
                            dell'Avatar allo stato dal vivo (l'evento u6:vivo di cielo.js); tolto, si ferma
     velo.livello(z)        cambia livello senza ricrearlo
     velo.partita([p])      cambia la partita (o, senza argomento, la rilegge dalla funzione) e rilegge
     velo.vivo(stato)       uno stato dal vivo in piu' (se chi chiama li riceve piu' spesso di cielo.js)
     velo.aggiorna()        rilegge subito dalla cronaca il livello mostrato
     velo.velata(x, y[, z]) true se la casella e' sotto il velo pieno: per non disegnarci luoghi, personaggi e oggetti
                            e per togliere dalla ricerca cio' che vi sta sotto. z di serie e' il livello mostrato; con
                            un altro livello, se i suoi dati non sono ancora letti (o sono vecchi di un minuto) li
                            chiede alla cronaca e intanto risponde true (poi parte 'dati'). false se lo strato non e'
                            sulla carta, cioe' col velo spento
     velo.carica([livelli]) legge i livelli (di serie tutti, 0-5) che non ha ancora o che sono vecchi di un minuto;
                            Promise risolta a letture finite (true se riuscite tutte)
     velo.info()            { livello, zone, totale, pronto, caricando, errore, testo } del livello mostrato
     velo.on('cambio', fn)  mentre e' sulla carta, quando cambia cio' che il velo copre sul livello mostrato o la riga
                            di stato; l'evento porta info e carta (true se e' cambiata la carta coperta: solo allora
                            servono da rifare luoghi, personaggi e oggetti). Piu' cambiamenti di fila fanno un evento
                            solo. Chi mette o toglie lo strato rifa' da se' luoghi, personaggi e oggetti: carta conta
                            solo i cambiamenti dopo addTo
     velo.on('dati', fn)    quando cambia cio' che velata() risponde su un livello qualunque: dati letti o scoperti
                            dal vivo, lo strato messo sulla carta (appena letto il livello) o tolto. Chi cerca rifa' li'
                            la ricerca aperta. L'evento porta suCarta */
(function () {
  'use strict';
  var U6 = window.U6;
  if (!U6) return;

  var BLOCCO = 8;           // lato delle zone (telemetria.py, BLOCCO)
  var VISTA = 5;            // caselle viste per parte: finestra di 11x11 (N:gui/widgets/map_window.cpp:163)
  var RINNOVO = 60000;      // ogni minuto dalla cronaca, a pagina visibile, come Calore e Via (app.js)
  var TIENI_VIVO = 120000;  // una zona scoperta dal vivo vale da sola per due minuti (il cronista scrive ogni 30 s)
  var ZOOM_DETTAGLI = 3;    // da qui (zona di 16 px CSS) i quadretti e l'orlo intravisto
  var SBORDO = 1;           // px CSS di cui ogni tessera copre la vicina (vedi _initTile)
  var TUTTI = [0, 1, 2, 3, 4, 5];
  var LIVELLI = ['In superficie', 'Nei sotterranei, livello 1', 'Nei sotterranei, livello 2',
    'Nei sotterranei, livello 3', 'Nei sotterranei, livello 4', 'Nella Terra dei Gargoyle'];

  // i dati per la pagina, comuni a tutti gli strati: chiave 'partita:livello' ('r' la piu' recente)
  var DATI = {};            // -> { bit: Uint8Array (una cella per zona), zone: n, quando: istante della lettura }
  var LOCALI = {};          // -> { 'cx,cy': istante } zone scoperte dal vivo, finche' il cronista non le ha scritte
  var VER = {};             // -> n, cresce a ogni cambiamento di cio' che il velo copre su quel livello
  var IN_CORSO = {};        // -> la Promise della lettura in corso (una sola per chiave)
  var FALLITA = {};         // -> istante dell'ultima lettura fallita: velata() non ritenta prima di un minuto

  function lato(z) { return z === 0 ? 1024 : 256; }
  function zone(z) { return lato(z) / BLOCCO; }
  function numero(n) { return Number(n).toLocaleString('it-IT'); }
  function percento(a, b) {
    if (!b || !a) return '0%';
    var p = a / b * 100;
    return (p < 0.1 ? '< 0,1' : p.toLocaleString('it-IT', { maximumFractionDigits: p < 10 ? 1 : 0 })) + '%';
  }
  function livelloValido(z) { z = +z; return z >= 0 && z <= 5 && Math.floor(z) === z ? z : 0; }
  function eLivello(z) { return z !== null && z !== '' && typeof z !== 'boolean' && +z >= 0 && +z <= 5 && Math.floor(+z) === +z; }
  function partitaValida(p) { return p === null || p === undefined || p === '' || !isFinite(+p) ? null : Math.max(0, Math.floor(+p)); }
  function chiave(partita, z) { return (partita === null ? 'r' : String(partita)) + ':' + z; }
  function cresce(k) { VER[k] = (VER[k] || 0) + 1; }
  function fresco(k) { return !!DATI[k] && Date.now() - DATI[k].quando < RINNOVO; }

  // --- lo spoiler ---------------------------------------------------------------------------------------------------
  // il livello di spoiler: 0, 1 o 2; un valore che non si capisce vale come il di serie di comune.js (1)
  function livelloSpoiler(s) {
    if (s === undefined) s = U6.spoiler ? U6.spoiler() : 1;
    s = +s;
    return s === 0 || s === 1 || s === 2 ? s : 1;
  }
  // con «Nessuno» il velo non si spegne; con «Prudente» e «Tutto» si'
  function obbligato(spoiler) { return livelloSpoiler(spoiler) === 0; }
  // senza una scelta di chi guarda: acceso solo con «Nessuno», dove e' obbligato; con «Prudente» e «Tutto» spento
  function predefinito(spoiler) { return livelloSpoiler(spoiler) === 0; }
  function acceso(spoiler, scelta) {
    if (obbligato(spoiler)) return true;
    return typeof scelta === 'boolean' ? scelta : predefinito(spoiler);
  }
  function perche(spoiler) {
    var s = livelloSpoiler(spoiler), cosa = 'copre le zone mai attraversate, e la ricerca non trova ciò che vi sta sotto.';
    if (s === 0) return 'Con lo spoiler «Nessuno» il velo resta acceso: ' + cosa;
    return 'Con lo spoiler «' + (s === 1 ? 'Prudente' : 'Tutto') + '» il velo si accende a scelta (di serie è spento, e ' +
      'questo browser ricorda la scelta). Acceso, ' + cosa;
  }

  // --- i dati -------------------------------------------------------------------------------------------------------
  // legge dalla cronaca le zone visitate di un livello, una lettura alla volta per chiave: aggiorna DATI (e VER se
  // cambia qualcosa) e lascia scadere le zone scoperte dal vivo che il cronista non ha scritto. Promise, rifiutata se
  // la cronaca non risponde (i dati di prima restano)
  function leggi(partita, z) {
    var k = chiave(partita, z);
    if (IN_CORSO[k]) return IN_CORSO[k];
    var par = { z: z, metrica: 'presenza' };
    if (partita !== null) par.partita = partita;
    var p = Promise.resolve().then(function () { return U6.api('calore', null, par); }).then(function (r) {
      if (!r || r.errore || !Array.isArray(r.celle)) throw new Error(r && r.errore || 'risposta vuota');
      var lz = zone(z), bit = new Uint8Array(lz * lz), conta = 0;
      r.celle.forEach(function (c) {
        if (!Array.isArray(c)) return;
        var cx = +c[0], cy = +c[1];
        if (cx >= 0 && cy >= 0 && cx < lz && cy < lz && Math.floor(cx) === cx && Math.floor(cy) === cy && +c[2] > 0 &&
          !bit[cy * lz + cx]) { bit[cy * lz + cx] = 1; conta++; }
      });
      var prima = DATI[k];
      if (!prima || prima.zone !== conta || prima.bit.some(function (b, i) { return b !== bit[i]; })) cresce(k);
      DATI[k] = { bit: bit, zone: conta, quando: Date.now() };
      delete FALLITA[k];
      // quelle scoperte dal vivo restano finche' il cronista ha avuto il tempo di scriverle, poi vale la cronaca:
      // se non le ha scritte (cronista spento) tornano sotto il velo
      var loc = LOCALI[k] || {}, ora = Date.now();
      Object.keys(loc).forEach(function (c) {
        if (ora - loc[c] <= TIENI_VIVO) return;
        delete loc[c];
        var q = c.split(',');
        if (!bit[+q[1] * lz + +q[0]]) cresce(k);
      });
    });
    IN_CORSO[k] = p;
    p.then(function () { if (IN_CORSO[k] === p) delete IN_CORSO[k]; },
      function () { if (IN_CORSO[k] === p) delete IN_CORSO[k]; FALLITA[k] = Date.now(); });
    return p;
  }

  // i colori del velo dai ruoli della pagina (cambiano col tema); il pixel di gioco in px CSS
  function colori() {
    var s = getComputedStyle(document.documentElement);
    var leggi = function (n, d) { return (s.getPropertyValue(n) || '').trim() || d; };
    return { carta: leggi('--carta', '#fff7c3'), quadretti: leggi('--carta-2', '#ffef86'),   // 31 32
      px: U6.pixel ? U6.pixel() : 2 };
  }

  var Classe = null;

  function classe(L) {
    if (Classe) return Classe;
    Classe = L.GridLayer.extend({
      options: { tileSize: 256, updateWhenZooming: false, keepBuffer: 2, noWrap: true, className: 'strato-esplorata' },

      initialize: function (mappa, opzioni) {
        opzioni = opzioni || {};
        var pane = opzioni.pane || 'esplorata';
        L.GridLayer.prototype.initialize.call(this, { pane: pane });
        this._mappa = mappa;
        this._z = livelloValido(opzioni.livello !== undefined ? opzioni.livello : opzioni.z);
        this._chiedi = typeof opzioni.partita === 'function' ? opzioni.partita : null;
        this._partita = this._chiedi ? partitaValida(this._chiedi()) : partitaValida(opzioni.partita);
        this._richiesta = 0;
        this._errore = null;
        this._caricando = false;
        this._colori = colori();
        this._ascolti = null;
        this._disegnata = null;   // la carta coperta delle tessere sulla carta (_copertura())
        this._firma = null;       // l'ultimo 'cambio' annunciato: lo stesso non si ripete
        this._cartaAnnunciata = null;
        this._datiVisti = null;   // l'ultimo 'dati' annunciato
        this._coda = {};          // eventi in attesa della fine del giro (uno solo per tipo)
        this.options.bounds = L.latLngBounds([0, 0], [lato(this._z), lato(this._z)]);
        if (!mappa.getPane(pane)) {
          var p = mappa.createPane(pane);
          p.style.zIndex = String(opzioni.zIndex || 385);
          p.style.pointerEvents = 'none';
        }
      },

      // sulla carta: ascolta preferenze, visibilita' e stato dal vivo, rilegge ogni minuto; tolto, smette
      onAdd: function (mappa) {
        this._colori = colori();              // prima delle tessere: il tema puo' essere cambiato mentre era tolto
        this._disegnata = this._copertura();  // le tessere nuove si disegnano coi dati di adesso
        // chi mette lo strato rifa' da se' luoghi, personaggi e oggetti: 'cambio' porta carta true solo per cio' che
        // cambia dopo
        this._cartaAnnunciata = this._disegnata;
        L.GridLayer.prototype.onAdd.call(this, mappa);
        var io = this;
        if (!this._ascolti) {
          this._ascolti = {
            'u6:preferenze': function () { io._colori = colori(); io._ridisegna(); },
            'u6:vivo': function (e) { if (e && e.detail && e.detail.stato) io.vivo(e.detail.stato); },
            visibilitychange: function () { if (document.visibilityState === 'visible') io.aggiorna(); }
          };
          Object.keys(this._ascolti).forEach(function (k) { document.addEventListener(k, io._ascolti[k]); });
          this._timer = setInterval(function () { if (!document.hidden) io.aggiorna(); }, RINNOVO);
        }
        this._datiVisti = null;   // messo sulla carta: velata() ora risponde, 'dati' riparte appena letto il livello
        this.aggiorna();
      },
      onRemove: function (mappa) {
        var io = this;
        if (this._ascolti) {
          Object.keys(this._ascolti).forEach(function (k) { document.removeEventListener(k, io._ascolti[k]); });
          this._ascolti = null;
          clearInterval(this._timer);
        }
        this._richiesta++;          // una lettura in corso non ridisegna piu'
        this._caricando = false;
        L.GridLayer.prototype.onRemove.call(this, mappa);
        // tolto: velata() risponde false dappertutto (a fine giro, quando Leaflet ha staccato lo strato)
        this._datiVisti = null;
        this._inCoda('dati', function () { return { suCarta: false }; });
      },

      // --- stato ---------------------------------------------------------------------------------------------
      _chiave: function (z) { return chiave(this._partita, z === undefined ? this._z : z); },
      // la carta coperta sul livello mostrato: cambia coi dati, il livello, la partita, le zone scoperte dal vivo
      _copertura: function () { var k = this._chiave(); return k + '#' + (VER[k] || 0); },
      // la zona e' visitata (dalla cronaca o dal vivo)? Fuori dalla carta non c'e' velo
      _visitata: function (d, loc, n, cx, cy) {
        if (cx < 0 || cy < 0 || cx >= n || cy >= n) return true;
        return (d && d.bit[cy * n + cx] === 1) || !!(loc && loc[cx + ',' + cy]);
      },
      // un evento alla fine del giro: piu' cambiamenti di fila (livello e partita insieme, dati e dal vivo) ne fanno
      // uno solo, calcolato allora
      _inCoda: function (tipo, dettaglio) {
        var io = this, primo = !this._coda[tipo];
        this._coda[tipo] = dettaglio;
        if (!primo) return;
        Promise.resolve().then(function () {
          var d = io._coda[tipo];
          delete io._coda[tipo];
          var e = d && d();
          if (e) io.fire(tipo, e);
        });
      },
      // le tessere rifatte se la carta coperta e' cambiata, poi l'annuncio
      _allinea: function () {
        var c = this._copertura();
        if (c !== this._disegnata) { this._disegnata = c; this._ridisegna(); }
        this._annuncia();
      },
      // 'cambio' solo sulla carta, e solo quando cambia cio' che il velo copre o la riga di stato: chi ascolta
      // ridisegna luoghi, personaggi e oggetti, e la rilettura di ogni minuto di solito non cambia nulla
      _annuncia: function () {
        var io = this;
        this._inCoda('cambio', function () {
          if (!io._map) return null;
          var i = io.info(), c = io._copertura(), firma = [c, i.testo].join('|');
          if (firma === io._firma) return null;
          io._firma = firma;
          var carta = c !== io._cartaAnnunciata;
          io._cartaAnnunciata = c;
          return { info: i, carta: carta };
        });
      },
      // 'dati' quando cambia cio' che velata() risponde su un livello qualunque della partita
      _notaDati: function () {
        var io = this;
        this._inCoda('dati', function () {
          if (!io._map) return null;
          var f = (io._partita === null ? 'r' : io._partita) + '|' + TUTTI.map(function (z) {
            var k = io._chiave(z);
            return (VER[k] || 0) + (DATI[k] ? '' : '?');
          }).join(',');
          if (f === io._datiVisti) return null;
          io._datiVisti = f;
          return { suCarta: true };
        });
      },
      // i dati di un altro livello, se mancano o sono vecchi: letti senza fretta, poi 'dati'
      _serve: function (z) {
        var k = this._chiave(z);
        if (IN_CORSO[k] || fresco(k) || (FALLITA[k] && Date.now() - FALLITA[k] < RINNOVO)) return;
        var io = this, fine = function () { if (io._map) io._notaDati(); };
        leggi(this._partita, z).then(fine, fine);
      },

      // --- dati ----------------------------------------------------------------------------------------------
      aggiorna: function () {
        if (!this._map) return Promise.resolve();
        var io = this, n = ++this._richiesta;
        this._caricando = true;
        this._annuncia();
        return leggi(this._partita, this._z).then(function () {
          if (n === io._richiesta) io._errore = null;
        }, function () {
          if (n === io._richiesta) io._errore = 'La cronaca non si legge in questo momento: riprovo fra un minuto.';
        }).then(function () {
          if (n !== io._richiesta || !io._map) return;
          io._caricando = false;
          io._allinea();          // la stessa carta di un minuto fa non si ridisegna
          io._notaDati();
        });
      },
      carica: function (livelli) {
        var io = this, partita = this._partita;
        var zz = (livelli === undefined || livelli === null ? TUTTI : [].concat(livelli)).filter(eLivello).map(Number);
        return Promise.all(zz.map(function (z) {
          if (fresco(chiave(partita, z))) return true;
          return leggi(partita, z).then(function () { return true; }, function () { return false; });
        })).then(function (esiti) {
          if (io._map) { io._allinea(); io._notaDati(); }
          return esiti.every(Boolean);
        });
      },

      // --- interfaccia ---------------------------------------------------------------------------------------
      livello: function (z) {
        z = livelloValido(z);
        if (z === this._z) return this;
        this._z = z;
        this.options.bounds = L.latLngBounds([0, 0], [lato(z), lato(z)]);
        this._richiesta++;
        this._caricando = false;
        this._disegnata = this._copertura();
        if (this._map) { this.redraw(); this.aggiorna(); }
        this._annuncia();
        return this;
      },
      partita: function (p) {
        var nuova = arguments.length ? partitaValida(p) : this._chiedi ? partitaValida(this._chiedi()) : this._partita;
        var cambia = nuova !== this._partita;
        this._partita = nuova;
        this._richiesta++;
        this._caricando = false;
        if (cambia && this._map) { this._allinea(); this._notaDati(); }   // i dati gia' letti di quella partita, o velo pieno
        if (this._map) this.aggiorna();   // anche se e' la stessa: intanto puo' essere andata avanti
        return this;
      },
      vivo: function (stato) {
        // una partita scelta negli Annali non e' quella in corso; «tutte» la comprende
        if (!stato || (this._partita !== null && this._partita !== 0)) return this;
        var x = +stato.x, y = +stato.y, z = +stato.z;
        if (!isFinite(x) || !isFinite(y) || !eLivello(stato.z)) return this;
        var k = this._chiave(z), n = zone(z), cx = Math.floor(x / BLOCCO), cy = Math.floor(y / BLOCCO);
        if (cx < 0 || cy < 0 || cx >= n || cy >= n) return this;
        var d = DATI[k];
        if (d && d.bit[cy * n + cx]) return this;
        var loc = LOCALI[k] || (LOCALI[k] = {}), nuova = !loc[cx + ',' + cy];
        loc[cx + ',' + cy] = Date.now();
        if (!nuova) return this;
        cresce(k);
        // tolto dalla carta non si annuncia niente: rimesso, disegna gia' coi dati nuovi
        if (this._map) { this._allinea(); this._notaDati(); }
        return this;
      },
      velata: function (x, y, z) {
        if (!this._map) return false;
        if (z === undefined || z === null) z = this._z;
        else if (!eLivello(z)) return true;          // un livello che non c'e': nel dubbio, velato
        else z = +z;
        x = +x; y = +y;
        if (!isFinite(x) || !isFinite(y)) return true;
        x = Math.floor(x); y = Math.floor(y);
        if (z !== this._z) this._serve(z);
        var k = this._chiave(z), d = DATI[k], loc = LOCALI[k], n = zone(z);
        var cx = Math.floor(x / BLOCCO), cy = Math.floor(y / BLOCCO);
        if (this._visitata(d, loc, n, cx, cy)) return false;
        // l'orlo intravisto: una zona visitata a meno di VISTA caselle
        var dx = x - cx * BLOCCO, dy = y - cy * BLOCCO;
        for (var i = -1; i <= 1; i++) {
          for (var j = -1; j <= 1; j++) {
            if ((i || j) && this._visitata(d, loc, n, cx + i, cy + j) && cx + i >= 0 && cy + j >= 0 && cx + i < n && cy + j < n &&
              (i === 0 || (i < 0 ? dx < VISTA : dx >= BLOCCO - VISTA)) && (j === 0 || (j < 0 ? dy < VISTA : dy >= BLOCCO - VISTA))) return false;
          }
        }
        return true;
      },
      info: function () {
        var chiave = this._chiave(), d = DATI[chiave], loc = LOCALI[chiave] || {}, n = zone(this._z);
        var locali = Object.keys(loc).filter(function (k) { var c = k.split(','); return !(d && d.bit[+c[1] * n + +c[0]]); }).length;
        var visitate = (d ? d.zone : 0) + locali, p = this._partita;
        var di = p === null ? 'nella partita più recente' : p === 0 ? 'in tutte le partite' : 'nella partita n. ' + p;
        var i = { livello: this._z, zone: visitate, totale: n * n, pronto: !!d, caricando: this._caricando, errore: this._errore };
        if (this._errore && !d) i.testo = this._errore + ' Intanto è tutto velato.';
        else if (!d) i.testo = 'Un momento: leggo dove siete stati…';
        else i.testo = LIVELLI[this._z] + ' ' + (visitate ? 'avete esplorato ' + numero(visitate) + (visitate === 1 ? ' zona' : ' zone') +
          ' di 8×8 caselle su ' + numero(n * n) + ' (' + percento(visitate, n * n) + '), ' + di + '.'
          : 'non avete ancora esplorato nulla, ' + di + '.') + (this._errore ? ' ' + this._errore : '');
        return i;
      },

      // --- disegno -------------------------------------------------------------------------------------------
      // ogni tessera sborda di un px CSS a destra e in basso sulla vicina, con lo stesso disegno: con una densita'
      // frazionaria (1,25, 1,5) due tessere accostate lascerebbero fra loro una riga di pixel coperti a meta', dove la
      // carta sotto trasparirebbe in un colore fuori dalla tavolozza
      _initTile: function (tela) {
        L.GridLayer.prototype._initTile.call(this, tela);
        var lt = this.getTileSize();
        tela.style.width = lt.x + SBORDO + 'px';
        tela.style.height = lt.y + SBORDO + 'px';
      },
      createTile: function (coords) {
        var tela = document.createElement('canvas');
        this._disegna(tela, coords);
        return tela;
      },
      // ridisegna le tessere che ci sono, senza toglierle (redraw() le rifarebbe e la carta lampeggerebbe)
      _ridisegna: function () {
        if (!this._map || !this._tiles) return;
        for (var k in this._tiles) {
          if (Object.prototype.hasOwnProperty.call(this._tiles, k)) this._disegna(this._tiles[k].el, this._tiles[k].coords);
        }
      },
      _disegna: function (tela, coords) {
        var dpr = window.devicePixelRatio || 1, lt = this.getTileSize(), lx = lt.x + SBORDO, ly = lt.y + SBORDO;
        var W = Math.round(lx * dpr), H = Math.round(ly * dpr);
        if (tela.width !== W || tela.height !== H) { tela.width = W; tela.height = H; }
        tela.style.width = lx + 'px';
        tela.style.height = ly + 'px';
        tela.style.imageRendering = 'pixelated';
        var ctx = tela.getContext('2d');
        ctx.imageSmoothingEnabled = false;
        ctx.clearRect(0, 0, W, H);
        var z = this._z, n = zone(z), chiave = this._chiave(), d = DATI[chiave], loc = LOCALI[chiave];
        var scala = Math.pow(2, coords.z) / 4;             // px CSS per casella (CRS di app.js: 16 allo zoom 6)
        var passo = BLOCCO * scala;                        // px CSS per zona
        var gx = coords.x * lt.x, gy = coords.y * lt.y;    // l'origine della tessera nello strato, in px CSS
        var cx0 = Math.max(0, Math.floor(gx / passo)), cx1 = Math.min(n, Math.ceil((gx + lx) / passo));
        var cy0 = Math.max(0, Math.floor(gy / passo)), cy1 = Math.min(n, Math.ceil((gy + ly) / passo));
        if (cx0 >= cx1 || cy0 >= cy1) return;
        // i bordi delle zone arrotondati tutti allo stesso modo: zone accanto combaciano senza fessure ne' sovrapposizioni
        var X = function (v) { return Math.round((v - gx) * dpr); }, Y = function (v) { return Math.round((v - gy) * dpr); };
        var io = this, vis = function (cx, cy) { return io._visitata(d, loc, n, cx, cy); };
        var cx, cy, x0, y0, x1, y1;
        // il velo pieno, a strisce orizzontali di zone non visitate
        ctx.fillStyle = this._colori.carta;
        for (cy = cy0; cy < cy1; cy++) {
          y0 = Y(cy * passo); y1 = Y((cy + 1) * passo);
          for (cx = cx0; cx < cx1; cx++) {
            if (vis(cx, cy)) continue;
            var fine = cx;
            while (fine + 1 < cx1 && !vis(fine + 1, cy)) fine++;
            x0 = X(cx * passo); x1 = X((fine + 1) * passo);
            ctx.fillRect(x0, y0, x1 - x0, y1 - y0);
            cx = fine;
          }
        }
        if (coords.z < ZOOM_DETTAGLI) return;
        var px = Math.max(1, Math.round(this._colori.px * dpr));   // un pixel di gioco, in pixel dello schermo
        // i quadretti: il lato alto e sinistro di ogni zona velata, un pixel di gioco
        ctx.fillStyle = this._colori.quadretti;
        for (cy = cy0; cy < cy1; cy++) {
          for (cx = cx0; cx < cx1; cx++) {
            if (vis(cx, cy)) continue;
            x0 = X(cx * passo); y0 = Y(cy * passo); x1 = X((cx + 1) * passo); y1 = Y((cy + 1) * passo);
            ctx.fillRect(x0, y0, px, y1 - y0);
            ctx.fillRect(x0, y0, x1 - x0, px);
          }
        }
        // l'orlo intravisto: nelle zone velate accanto a una visitata, le VISTA caselle verso di lei a retino (un pixel
        // di gioco si', uno no, a scacchi; il motivo parte dall'origine dello strato, cosi' le tessere combaciano)
        var retino = document.createElement('canvas'), rc;
        retino.width = retino.height = 2 * px;
        rc = retino.getContext('2d');
        rc.fillStyle = this._colori.carta;
        rc.fillRect(0, 0, px, px);
        rc.fillRect(px, px, px, px);
        var motivo = ctx.createPattern(retino, 'repeat');
        var resto = function (a) { return ((a % (2 * px)) + 2 * px) % (2 * px); };
        var ox = resto(Math.round(gx * dpr)), oy = resto(Math.round(gy * dpr));
        if (motivo.setTransform && window.DOMMatrix) motivo.setTransform(new DOMMatrix().translate(-ox, -oy));
        var v = VISTA * scala, b = BLOCCO * scala;
        // il lato interno dell'orlo (fra retino e velo pieno) cade sulla maglia del retino: niente mezzi pixel di gioco
        var passoRetino = function (w, origine) { return Math.round(Math.round(w * dpr) / px) * px - Math.round(origine * dpr); };
        var SX = function (v) { return passoRetino(v, gx); }, SY = function (v) { return passoRetino(v, gy); };
        for (cy = cy0; cy < cy1; cy++) {
          for (cx = cx0; cx < cx1; cx++) {
            if (vis(cx, cy)) continue;
            var rett = [];
            for (var i = -1; i <= 1; i++) {
              for (var j = -1; j <= 1; j++) {
                if (!(i || j) || cx + i < 0 || cy + j < 0 || cx + i >= n || cy + j >= n || !vis(cx + i, cy + j)) continue;
                // la parte della zona entro VISTA caselle dalla vicina (i, j), in pixel della tessera: i lati sul bordo
                // della zona come il velo, quelli interni sulla maglia del retino
                var zx = cx * passo, zy = cy * passo;
                rett.push([i > 0 ? SX(zx + b - v) : X(zx), j > 0 ? SY(zy + b - v) : Y(zy),
                  i < 0 ? SX(zx + v) : X(zx + b), j < 0 ? SY(zy + v) : Y(zy + b)]);
              }
            }
            if (!rett.length) continue;
            rett.forEach(function (r) { ctx.clearRect(r[0], r[1], r[2] - r[0], r[3] - r[1]); });
            ctx.fillStyle = motivo;
            rett.forEach(function (r) { ctx.fillRect(r[0], r[1], r[2] - r[0], r[3] - r[1]); });
          }
        }
      }
    });
    return Classe;
  }

  function strato(L, mappa, opzioni) {
    var C = classe(L);
    return new C(mappa, opzioni);
  }

  U6.Esplorata = { strato: strato, obbligato: obbligato, predefinito: predefinito, acceso: acceso, perche: perche,
    BLOCCO: BLOCCO, VISTA: VISTA };
}());
