/* Il sestante e la sfera di cristallo sulla Mappa (PROGETTO_F5.md 6.2, proposta 7, con le correzioni di
   studio/critica_meccaniche.md, proposta 7). Contratto F5.4 (agente ASTRONOMO):
     U6.Sestante.testo(x, y[, z])  -> «Lat. 8 S, long. 1 W» come la stringa italiana del gioco, ma con W per l'ovest
                                      (il sestante di ScummVM in italiano scrive «O»: traduzione/scummvm_extra.po,
                                      contesto motore/compass, e la sfera di cristallo «O» non lo accetta); null dove il
                                      sestante non funziona (sotterranei, livelli 1-4)
     U6.Sestante.sfera(x, y[, z])  -> le coordinate da scrivere nella sfera di cristallo per vedere (x, y):
                                      { lat: '9S', lon: '1W', testo: '9S 1W', centro: {x, y, z}, fuori, limitato,
                                        sestante }: fuori se il punto non sta nella visione (11x11 caselle intorno al
                                        centro) e va cercato spostandola; limitato se il grado e' quello estremo
   e, in piu', gradi(x, y, z) (i numeri del sestante), leggi(testo, 'lat'|'lon') (come il motore legge cio' che si
   scrive nella sfera) e rischio(intelligenza) (la probabilita' di ferirsi usandola).
   Tutti i calcoli sono quelli del motore, portati riga per riga dal C++ di Nuvie della nostra ScummVM
   (N: = scummvm-it/engines/ultima/nuvie/; numeri di riga del 30/09/2026, che si spostano con le patch: il nome della
   funzione resta). Il banco di prova che li confronta col C++ compilato e' in scratchpad f54/astronomo/banco.
   Solo funzioni pure: niente DOM, niente rete. */
(function () {
  'use strict';

  var U6 = window.U6 = window.U6 || {};

  function intero(v) {
    v = Number(v);
    return isFinite(v) ? Math.floor(v) : NaN;
  }

  // U6UseCode::use_sextant (N:usecode/u6_usecode.cpp:2401-2439):
  //   if (location.z == 0 || location.z == 5) {
  //     x = location.x / (location.z ? 2 : 8);           uint16: divisione intera
  //     if (x > 38) { lon = "E"; x -= 38; } else { x = 38 - x; lon = "W"; }
  //     y = location.y / (location.z ? 2 : 8);
  //     if (y > 45) { lat = "S"; y -= 45; } else { y = 45 - y; lat = "N"; }
  //   } else "Not usable"
  // Il centro (0 N, 0 W) e' il castello di Lord British: 38*8 = 304, 45*8 = 360. Nella Terra dei Gargoyle (z 5, una
  // mappa di 256 caselle) un grado vale 2 caselle.
  function gradi(x, y, z) {
    x = intero(x); y = intero(y); z = intero(z || 0);
    if (isNaN(x) || isNaN(y) || x < 0 || y < 0) return null;
    if (z !== 0 && z !== 5) return null;
    var d = z ? 2 : 8;
    var gx = Math.floor(x / d) & 0xffff, gy = Math.floor(y / d) & 0xffff, lon, lat;
    if (gx > 38) { lon = 'E'; gx -= 38; } else { gx = 38 - gx; lon = 'W'; }
    if (gy > 45) { lat = 'S'; gy -= 45; } else { gy = 45 - gy; lat = 'N'; }
    return { lat: gy, ns: lat, lon: gx, ew: lon };
  }

  // "\nLat. %d %s, long. %d %s\n" (traduzione/scummvm_extra.po, msgid "\n%d{%s, %d{%s\n"), con W e non O
  function testo(x, y, z) {
    var g = gradi(x, y, z);
    return g ? 'Lat. ' + g.lat + ' ' + g.ns + ', long. ' + g.lon + ' ' + g.ew : null;
  }

  // U6UseCode::parseLatLongString (N:usecode/u6_usecode.cpp:1481-1510): le cifre si accumulano; il primo carattere che
  // non e' una cifra decide e chiude la lettura: N (per la latitudine) e W (per la longitudine) rendono il numero
  // negativo, S ed E lo lasciano com'e', qualunque altro carattere (anche lo spazio, anche la O dell'italiano) lo
  // porta a 100, fuori limite: la sfera non mostra niente e non lo dice. Senza lettera il numero vale come S o E.
  // Il valore e' un sint16: con molte cifre si tronca come in C.
  function leggi(s, modo) {
    s = String(s == null ? '' : s);
    var val = 0, i, c;
    for (i = 0; i < s.length; i++) {
      c = s.charAt(i);
      if (c < '0' || c > '9') {
        c = c.toUpperCase();
        if (modo === 'lat') {
          if (c === 'N' || c === 'S') { if (c === 'N') val = -val; } else val = 100;
        } else if (c === 'E' || c === 'W') { if (c === 'W') val = -val; } else val = 100;
        break;
      }
      val = val * 10 + s.charCodeAt(i) - 48;
      val = (val << 16) >> 16;                         // sint16
    }
    return (val << 16) >> 16;
  }

  // U6UseCode::use_crystal_ball (N:usecode/u6_usecode.cpp:1514-1573), dopo la lettura:
  //   if (lat > 80 || lat < -44) niente;   loc.y = lat * 8 + 360;
  //   if (lon > 88 || lon < -37) niente;   loc.x = lon * 8 + 304;
  //   if (loc.z != 0) { loc.x = loc.x / 4; loc.y = loc.y / 4; }     la z e' quella di chi usa la sfera
  // e la visione (WizardEyeEffect) si apre centrata su loc, larga come la finestra della mappa: 11x11 caselle, 5 per
  // parte. Qui si sceglie il grado piu' vicino al punto, cosi' il punto cade al piu' 4 caselle (in superficie; 1 sotto
  // terra, dove un grado vale 2 caselle) dal centro della visione: col grado del sestante, che tronca, poteva finirne
  // a 7, fuori dallo schermo. Oltre i limiti si prende il grado estremo ('limitato'); 'fuori' dice se il punto resta
  // fuori dalla visione (solo in superficie, lungo i bordi: x 0-2 e 1014-1023, y 0-2 e 1006-1023): la visione si apre
  // li' e il punto va cercato spostandola.
  var LAT_MIN = -44, LAT_MAX = 80, LON_MIN = -37, LON_MAX = 88;
  var VISIONE = 5;                                     // caselle per parte dal centro: la finestra della mappa, 11x11

  function limita(v, a, b) { return v < a ? a : v > b ? b : v; }

  function sfera(x, y, z) {
    x = intero(x); y = intero(y); z = intero(z || 0);
    if (isNaN(x) || isNaN(y) || isNaN(z) || x < 0 || y < 0) return null;
    // in superficie loc = gradi*8 + centro; sotto terra (e nella Terra dei Gargoyle) loc = (gradi*8 + centro) / 4
    var lat = z === 0 ? Math.round((y - 360) / 8) : Math.round((4 * y - 360) / 8);
    var lon = z === 0 ? Math.round((x - 304) / 8) : Math.round((4 * x - 304) / 8);
    var limitato = lat < LAT_MIN || lat > LAT_MAX || lon < LON_MIN || lon > LON_MAX;
    lat = limita(lat, LAT_MIN, LAT_MAX) || 0;          // || 0: niente -0
    lon = limita(lon, LON_MIN, LON_MAX) || 0;
    var ly = lat * 8 + 360, lx = lon * 8 + 304;
    if (z !== 0) { lx = Math.floor(lx / 4); ly = Math.floor(ly / 4); }
    var fuori = Math.max(Math.abs(lx - x), Math.abs(ly - y)) > VISIONE;
    // 0 si scrive N e W, come lo dice il sestante (38 - 38 = 0 W); per la sfera 0N e 0S valgono uguale
    var tLat = (lat <= 0 ? -lat + 'N' : lat + 'S'), tLon = (lon <= 0 ? -lon + 'W' : lon + 'E');
    return { lat: tLat, lon: tLon, testo: tLat + ' ' + tLon, gradi: { lat: lat, lon: lon },
      centro: { x: lx, y: ly, z: z }, fuori: fuori, limitato: limitato, sestante: testo(x, y, z) };
  }

  // Il tiro salvezza della sfera (u6_usecode.cpp:1522): if (NUVIE_RAND() % 30 < (45 - intelligenza) / 2) la sfera
  // ferisce chi la usa di 1-10 punti e non mostra niente. La divisione e' intera, verso lo zero.
  // Da' la probabilita' (0-1), o null senza intelligenza.
  function rischio(intelligenza) {
    var i = intero(intelligenza);
    if (isNaN(i)) return null;
    var k = Math.trunc((45 - i) / 2);
    return limita(k, 0, 30) / 30;
  }

  U6.Sestante = { testo: testo, sfera: sfera, gradi: gradi, leggi: leggi, rischio: rischio,
    LIMITI: { lat: [LAT_MIN, LAT_MAX], lon: [LON_MIN, LON_MAX] } };
}());
