/* Il calcolo di «Come ci arrivo» (onda 4): la strada a piedi sulla griglia di dati/strade.json e il suo racconto.

   Gira in un Web Worker (lo avvia strade.js), cosi' la pagina non si ferma mai; lo stesso file si carica in Node per le
   prove (mappa/strumenti/prova_strade.mjs). La griglia, le classi e la regola di passaggio, che e' quella del motore, le
   spiega mappa/strumenti/genera_strade.py. Qui:

   - la ricerca e' un Dijkstra a secchi (i costi sono interi piccoli) su tutti e sei i livelli insieme: la superficie sono
     un milione di caselle. Un passo costa 5 piu' l'impedenza del terreno, 5 in piu' in diagonale: gli stessi punti movimento
     del gioco (Player::moveRelative, core/player.cpp), percio' la strada segue le strade. Paludi, lava, oggetti da spostare
     e salite in barca costano di piu', perche' chi gioca le evita;
   - una porta d'ingresso costa qualche passo in piu': non si taglia per casa d'altri quando si puo' girarci intorno;
   - una grotta o una buca prende chi ci cammina sopra (U6UseCode::enter_dungeon): non si attraversa, porta altrove;
   - dalla superficie si scende sottoterra solo se la meta e' sotto, o se non c'e' altro modo;
   - le prove, in ordine: a piedi con quello che si sa; per mare con quello che si sa; poi, solo per capire che cosa
     manca, con tutto aperto. Se si passa solo cosi', la risposta e' la stessa per una chiave, una porta segreta, una
     magia o una leva: la strada si ferma alla casella piu' vicina a cui si arriva, e il luogo dell'ostacolo non si dice.

   Il racconto conta i passi solo dove si possono seguire alla lettera («a sud per 5 passi, a sud-ovest per 3», rette()); se la
   linea dritta non e' libera dice «verso sud-ovest» e la strada la fa vedere il disegno.

   Che cosa si sa (sa): { tutto: con lo spoiler «Tutto» ogni passaggio e' noto; chiavi: {q: 1}, porte: {'x,y,z': 1} aperte
   dal giocatore, leve: {'q,z': 1} gia' usate (anche gli interruttori), alzate: {'q,z': 1} saracinesche aperte adesso,
   spenti: {'q,z': 1} campi elettrici spenti adesso, calati: {n: 1} ponti calati adesso }. Lo ricava sapere() dalla risposta di api.php?azione=strada_stato (inc/api_mappa.php), cioe' dalle chiavi nello
   zaino della compagnia e dalle porte, dalle leve e dagli argani che il giocatore ha usato.
   La saracinesca, il ponte e il corpo di guardia del castello di Lord British (q 1, ponte 0) si dicono sempre: la chiave
   la consegna il re all'inizio, e senza non si esce. */
(function (radice) {
  'use strict';

  var A = 65;                       // 'A', la prima classe
  var CHIUSA = 0, PALUDE = 5, FUOCO = 6, PORTA = 7, A_CHIAVE = 8, MAGICA = 9, SEGRETA = 10, SARACINESCA = 11, PONTE = 12,
    ACQUA = 13, CAMPO = 14, SPOSTABILE = 15, RIVA = 16;
  //            A  B  C  D   E   F   G    H  I  J  K  L  M  N  O  P    Q
  var COSTI = [0, 5, 7, 10, 16, 80, 420, 8, 0, 0, 0, 0, 5, 0, 0, 120, 12];
  var DIAGONALE = 5, IMBARCO = 240, SCALA = 10, SOGLIA = 60, SECCHI = 1024;
  var CASTELLO_LEVA = 1, CASTELLO_PONTE = 0, CASTELLO = [307, 352, 0];
  var GIRI = [[0, -1], [1, 0], [0, 1], [-1, 0], [1, -1], [1, 1], [-1, 1], [-1, -1]];

  // --- la griglia ---------------------------------------------------------------------------------------------------
  function apri(dati) {
    var inizio = [], n = 0;
    dati.lati.forEach(function (l) { inizio.push(n); n += l * l; });
    var g = new Uint8Array(n), i = 0;
    dati.griglie.forEach(function (t) {
      var k = 0, f = t.length;
      while (k < f) {
        var c = t.charCodeAt(k++) - A, q = 0, u;
        while (k < f && ((u = t.charCodeAt(k)) < A || u > 90)) { q = q * 36 + (u < 58 ? u - 48 : u - 87); k++; }
        q = q || 1;
        if (c) g.fill(c, i, i + q);
        i += q;
      }
    });
    if (i !== n) throw new Error('strade.json: griglia di ' + i + ' caselle, ne servono ' + n);
    var m = { dati: dati, g: g, n: n, inizio: inizio, lati: dati.lati, porte: {}, passaggi: {}, costo: new Int32Array(n), da: new Int32Array(n), via: new Int32Array(n) };
    dati.porte.forEach(function (p) { m.porte[indice(m, p[0], p[1], p[2])] = p; });
    dati.passaggi.forEach(function (p) { m.passaggi[indice(m, p[0], p[1], p[2])] = { a: indice(m, p[3], p[4], p[5]), tipo: p[6] }; });
    m.auto = new Uint8Array(n);     // 1 grotta o buca (prende da sola), 2 scala a pioli
    m.vano = new Uint8Array(n);     // 1 porta fra due stanze, 2 porta d'ingresso
    dati.porte.forEach(function (p) { m.vano[indice(m, p[0], p[1], p[2])] = p[6] ? 2 : 1; });
    Object.keys(m.passaggi).forEach(function (k) { m.auto[k] = m.passaggi[k].tipo >= 2 ? 1 : 2; });
    return m;
  }
  function indice(m, x, y, z) { return m.inizio[z] + y * m.lati[z] + x; }
  function casella(m, i) {
    var z = 5;
    while (m.inizio[z] > i) z--;
    i -= m.inizio[z];
    return [i % m.lati[z], Math.floor(i / m.lati[z]), z];
  }

  // le due porte del corpo di guardia del castello: le apre la chiave che Lord British da' all'inizio
  function delRe(p) { return p[3] === A_CHIAVE && p[5] === CASTELLO_LEVA && p[2] === 0; }

  // le caselle che si aprono con quello che si sa: [indice, classe nuova]
  function aperture(m, sa) {
    var out = [];
    m.dati.porte.forEach(function (p) {
      if (p[3] < A_CHIAVE) return;
      if (sa.tutto || delRe(p) || (sa.porte && sa.porte[p[0] + ',' + p[1] + ',' + p[2]]) || (p[3] === A_CHIAVE && p[5] && sa.chiavi && sa.chiavi[p[5]])) {
        out.push([indice(m, p[0], p[1], p[2]), PORTA]);
      }
    });
    m.dati.saracinesche.forEach(function (s) {
      if (s[4] && (sa.tutto || s[3] === CASTELLO_LEVA || (sa.leve && sa.leve[s[3] + ',' + s[2]]) || (sa.alzate && sa.alzate[s[3] + ',' + s[2]]))) out.push([indice(m, s[0], s[1], s[2]), PORTA]);
    });
    (m.dati.campi || []).forEach(function (p) {        // un campo elettrico di cui si e' gia' usato l'interruttore
      if (p[3] && sa.leve && sa.leve[p[3] + ',' + p[2]]) out.push([indice(m, p[0], p[1], p[2]), PORTA]);
    });
    m.dati.ponti.forEach(function (p, n) {
      if (sa.tutto || n === CASTELLO_PONTE || (sa.calati && sa.calati[n])) return;
      for (var y = p[1]; y <= p[3]; y++) for (var x = p[0]; x <= p[2]; x++) out.push([indice(m, x, y, p[4]), CHIUSA]);
    });
    return out;
  }

  // dalla risposta di strada_stato a «che cosa si sa». Il registro dice dov'era chi ha aperto, non dov'e' la porta: e' la
  // porta chiusa a chiave, sigillata o segreta piu' vicina, entro due passi, se non ce n'e' una comune piu' vicina
  function sapere(m, stato, tutto) {
    var sa = { tutto: !!tutto, chiavi: {}, porte: {}, leve: {}, alzate: {}, spenti: {}, calati: {} };
    if (!stato) return sa;
    function passi(x, y, p) { return Math.max(Math.abs(p[0] - x), Math.abs(p[1] - y)); }
    (stato.chiavi || []).forEach(function (q) { sa.chiavi[q] = 1; });
    (stato.aperte || []).forEach(function (a) {
      var quale = null, quanto = 3;
      m.dati.porte.forEach(function (p) {
        if (p[2] !== a[2] || passi(a[0], a[1], p) >= quanto || (a[4] ? p[3] !== SEGRETA : p[3] === SEGRETA)) return;
        if (a[3] && p[5] !== a[3]) return;
        quale = p; quanto = passi(a[0], a[1], p);
      });
      if (quale && quale[3] >= A_CHIAVE) sa.porte[quale[0] + ',' + quale[1] + ',' + quale[2]] = 1;
    });
    (stato.leve || []).forEach(function (l) {          // [q, z, volte]: ogni volta la saracinesca cambia
      var k = l[0] + ',' + l[1], prima = m.dati.saracinesche.filter(function (s) { return s[3] === l[0] && s[2] === l[1]; })[0];
      if (!prima) {                                    // un interruttore: i campi elettrici all'inizio sono tutti accesi
        if ((m.dati.campi || []).some(function (p) { return p[3] === l[0] && p[2] === l[1]; })) { sa.leve[k] = 1; if (l[2] % 2) sa.spenti[k] = 1; }
        return;
      }
      sa.leve[k] = 1;
      if (prima[4] ? l[2] % 2 : l[2] % 2 === 0) sa.alzate[k] = 1;
    });
    (stato.argani || []).forEach(function (a) {        // [x, y, z, calato]: l'ultima volta
      var quale = -1, quanto = 4;
      m.dati.argani.forEach(function (r) { if (r[2] === a[2] && passi(a[0], a[1], r) < quanto) { quanto = passi(a[0], a[1], r); quale = r[3]; } });
      if (quale >= 0) { if (a[3]) sa.calati[quale] = 1; else delete sa.calati[quale]; }
    });
    return sa;
  }

  // --- la ricerca ---------------------------------------------------------------------------------------------------
  // da (anche piu' d'uno), a: indici; opz: { nave, campi, scendi, raggio }. Rende { trovata, fine, vicina } e lascia costo, da e via in m
  function ricerca(m, da, a, opz) {
    var g = m.g, costo = m.costo, prima = m.da, via = m.via, auto = m.auto, vano = m.vano, passaggi = m.passaggi;
    var c = COSTI.slice(), secchi = [], pieni = 0, d = 0, i, k;
    if (opz.nave) c[ACQUA] = 4;
    if (opz.campi) c[CAMPO] = 30;
    costo.fill(-1);
    for (i = 0; i < SECCHI; i++) secchi.push([]);
    var meta = casella(m, a), raggio = opz.raggio || 0, vicina = -1, quanto = Infinity;
    [].concat(da).forEach(function (j) { costo[j] = 0; prima[j] = -1; via[j] = -1; secchi[0].push(j); pieni++; });
    function metti(j, nuovo, dove, per) {
      if (costo[j] !== -1 && costo[j] <= nuovo) return;
      costo[j] = nuovo; prima[j] = dove; via[j] = per;
      secchi[nuovo % SECCHI].push(j); pieni++;
    }
    while (pieni) {
      var s = secchi[d % SECCHI];
      if (!s.length) { d++; continue; }
      i = s.pop(); pieni--;
      if (costo[i] !== d) continue;                       // una copia vecchia: la casella e' gia' passata a meno
      var z = 5;
      while (m.inizio[z] > i) z--;
      var o = m.inizio[z], l = m.lati[z], x = (i - o) % l, y = (i - o - x) / l;
      if (z === meta[2]) {
        var dist = Math.max(Math.abs(x - meta[0]), Math.abs(y - meta[1]));
        if (dist < quanto) { quanto = dist; vicina = i; }
        if (dist <= raggio) return { trovata: true, fine: i, vicina: i, distanza: dist };
      }
      if (auto[i] === 2 && !(z === 0 && passaggi[i].tipo === 0 && !opz.scendi)) metti(passaggi[i].a, d + SCALA, i, -1);
      var qui = g[i], libere = [0, 0, 0, 0];
      for (k = 0; k < 8; k++) {
        var gx = GIRI[k][0], gy = GIRI[k][1], nx = x + gx, ny = y + gy;
        if (nx < 0 || ny < 0 || nx >= l || ny >= l) continue;
        var j = o + ny * l + nx, cl = g[j], w = c[cl];
        if (k < 4) libere[k] = w ? 1 : 0;
        if (!w) continue;
        if (k > 3) {
          // in diagonale: non fra due caselle chiuse, e mai di sbieco in un vano
          if (!libere[gy < 0 ? 0 : 2] && !libere[gx > 0 ? 1 : 3]) continue;
          if (cl === PORTA || qui === PORTA || vano[j] || vano[i]) continue;
          w += DIAGONALE;
        }
        if (vano[j] === 2) w += SOGLIA;
        // in barca e a terra: la riva e' dell'una e dell'altra (ci si cammina, e le scialuppe ci passano)
        if (cl === ACQUA && qui !== ACQUA) w += qui === RIVA ? IMBARCO / 8 : IMBARCO;
        else if (qui === ACQUA && cl !== ACQUA && cl !== RIVA) w += IMBARCO / 2;
        if (auto[j] === 1) {
          if (j === a) metti(j, d + w, i, -1);
          else if (z !== 0 || opz.scendi) metti(passaggi[j].a, d + w + SCALA, i, j);
          continue;
        }
        metti(j, d + w, i, -1);
      }
    }
    return { trovata: false, fine: vicina, vicina: vicina, distanza: quanto };
  }
  // le caselle dalla partenza alla fine: [[x, y, z]]; «via» e' la bocca della grotta fra un livello e l'altro
  function cammino(m, fine) {
    var out = [];
    for (var i = fine; i !== -1; i = m.da[i]) {
      out.push(casella(m, i));
      if (m.via[i] !== -1) out.push(casella(m, m.via[i]));
    }
    return out.reverse();
  }
  // i tratti sull'acqua di una strada: [[dal passo, al passo]] (il disegno li fa d'un altro colore)
  function acque(m, passi) {
    var out = [], da = -1;
    passi.forEach(function (p, i) {
      var c = m.g[indice(m, p[0], p[1], p[2])], su = c === ACQUA || (c === RIVA && da >= 0);
      if (su && da < 0) da = i;
      if (!su && da >= 0) { out.push([da, i]); da = -1; }
    });
    if (da >= 0) out.push([da, passi.length - 1]);
    return out;
  }
  // una casella da cui si puo' partire o arrivare: quella data o, se e' chiusa, la libera piu' vicina (entro r)
  function libera(m, p, r, acqua) {
    for (var q = 0; q <= r; q++) {
      for (var dy = -q; dy <= q; dy++) for (var dx = -q; dx <= q; dx++) {
        if (Math.max(Math.abs(dx), Math.abs(dy)) !== q) continue;
        var x = p[0] + dx, y = p[1] + dy;
        if (x < 0 || y < 0 || x >= m.lati[p[2]] || y >= m.lati[p[2]]) continue;
        var i = indice(m, x, y, p[2]), c = m.g[i];
        if (c !== CHIUSA && (c !== ACQUA || acqua)) return i;
      }
    }
    return -1;
  }

  // chi: { da: [x, y, z], a: [x, y, z], sa: {...}, nave: gia' in barca }
  function trova(m, chi) {
    var sa = chi.sa || {}, messe = [], esito = { esito: 'niente' };
    function con(quello, fai) {
      aperture(m, quello).forEach(function (v) { messe.push([v[0], m.g[v[0]]]); m.g[v[0]] = v[1]; });
      try { return fai(); } finally { while (messe.length) { var v = messe.pop(); m.g[v[0]] = v[1]; } }
    }
    function prova(quello, nave) {
      return con(quello, function () {
        var da = libera(m, chi.da, 3, true), a = indice(m, chi.a[0], chi.a[1], chi.a[2]), chiusa = !COSTI[m.g[a]] && !m.auto[a];
        if (da < 0) return null;
        var opz = { nave: nave || m.g[da] === ACQUA, campi: !!quello.tutto, scendi: chi.a[2] > 0, raggio: chiusa ? 1 : 0 }, r = ricerca(m, da, a, opz);
        if (!r.trovata && !opz.scendi && quello.tutto) { opz.scendi = true; r = ricerca(m, da, a, opz); }
        // chi sta dietro un banco o su una sedia: ci si parla da due passi, se di li' non lo separa un muro
        if (!r.trovata && r.vicina >= 0 && r.distanza <= 2 && chi.persona) r.trovata = true;
        r.passi = r.vicina >= 0 ? cammino(m, r.fine) : [];
        r.costo = r.vicina >= 0 ? m.costo[r.fine] : 0;
        return r;
      });
    }
    var r = prova(sa, false);
    if (!r) return esito;
    if (r.trovata) return { esito: 'piedi', passi: r.passi, costo: r.costo };
    // prima se ci si arriva in qualche modo: una ricerca sola risponde per tutte
    var ogni = prova({ tutto: true }, true);
    if (!ogni.trovata) return ogni.distanza <= 3 && chi.a[2] === 0 ? { esito: 'chiuso', passi: [] } : perAria(m, chi, con);
    var mare = prova(sa, true);
    if (mare.trovata) return { esito: 'nave', passi: mare.passi, costo: mare.costo };
    if (prova({ tutto: true }, false).trovata) return { esito: 'chiuso', passi: r.passi, costo: r.costo, distanza: r.distanza };
    return { esito: 'chiuso', mare: true, passi: mare.passi, costo: mare.costo, distanza: mare.distanza };
  }

  // ne' a piedi ne' per mare. portale: la meta sta dove arriva un portale della Sfera, o ci si va da li'; isolata: e' da dove
  // si parte che non si esce, neppure verso il castello di Lord British
  function perAria(m, chi, con) {
    return con({ tutto: true }, function () {
      var opz = { nave: true, campi: true, scendi: true, raggio: COSTI[m.g[indice(m, chi.a[0], chi.a[1], chi.a[2])]] ? 0 : 1 }, da = libera(m, chi.da, 3, true);
      var arrivi = (m.dati.portali || []).map(function (p) { return libera(m, p, 3, true); }).filter(function (i) { return i >= 0; });
      return { esito: 'aria', passi: [], portale: !!arrivi.length && ricerca(m, arrivi, indice(m, chi.a[0], chi.a[1], chi.a[2]), opz).trovata,
        isolata: !ricerca(m, da, indice(m, CASTELLO[0], CASTELLO[1], CASTELLO[2]), opz).trovata };
    });
  }

  // --- il racconto --------------------------------------------------------------------------------------------------
  var VERSI = ['nord', 'nord-est', 'est', 'sud-est', 'sud', 'sud-ovest', 'ovest', 'nord-ovest'];
  function verso(dx, dy) {
    if (!dx && !dy) return '';
    return VERSI[(Math.round(Math.atan2(dx, -dy) / (Math.PI / 4)) + 8) % 8];
  }
  function a(v) { return 'a ' + v; }
  // «a Britain», «sull'Isola di Sutek», «tra i Fuochi fatui» (luoghi.json, arrivo) -> «vicino a…»
  function vicino(l) { return 'vicino ' + (l.arrivo || 'a ' + l.nome).replace(/^sull'/, 'all\'').replace(/^tra i /, 'ai '); }
  function quanti(n) {
    if (n <= 1) return 'un passo';
    if (n > 12) n = n <= 60 ? Math.round(n / 5) * 5 : n <= 500 ? Math.round(n / 10) * 10 : Math.round(n / 50) * 50;
    return (n > 12 ? 'circa ' : '') + n.toLocaleString('it-IT') + ' passi';
  }
  function maiuscola(t) { return t.charAt(0).toUpperCase() + t.slice(1); }
  function dentro(r, p) { return p[0] >= r[0] && p[0] <= r[2] && p[1] >= r[1] && p[1] <= r[3]; }

  // le svolte che contano di un tratto (Douglas-Peucker): indici, estremi compresi, al piu' «max» pezzi
  function svolte(passi, i0, i1, max) {
    var tol = Math.max(5, (i1 - i0) * 0.03), punti;
    function taglia(u, v) {
      var p = passi[u], q = passi[v], dx = q[0] - p[0], dy = q[1] - p[1], lungo = Math.sqrt(dx * dx + dy * dy) || 1, peggio = 0, dove = -1;
      for (var k = u + 1; k < v; k++) {
        var e = Math.abs((passi[k][0] - p[0]) * dy - (passi[k][1] - p[1]) * dx) / lungo;
        if (lungo === 1) e = Math.max(Math.abs(passi[k][0] - p[0]), Math.abs(passi[k][1] - p[1]));
        if (e > peggio) { peggio = e; dove = k; }
      }
      if (peggio > tol) { taglia(u, dove); punti.push(dove); taglia(dove, v); }
    }
    do { punti = [i0]; taglia(i0, i1); punti.push(i1); tol *= 1.4; } while (punti.length - 1 > max);
    return punti;
  }

  // un tratto detto alla lettera: le rette libere ([[verso, passi], ...], al piu' RETTE) che vanno dal passo u al passo v,
  // ognuna fra due passi della strada; null se non bastano, e allora si dice solo «verso». Una retta e' libera se chi la segue
  // contando i passi non trova muri, porte, cose da spostare, paludi o fuochi che la strada non tocca gia'
  var RETTE = 3, LETTERALE = 60;
  function rette(m, passi, u, v, acqua) {
    var n = v - u, qui = {}, meglio = [[0, -1, 0]], k, j;            // per ogni passo: [quante rette, da quale passo, quale verso]
    if (n > LETTERALE) return null;
    for (k = 0; k <= n; k++) qui[indice(m, passi[u + k][0], passi[u + k][1], passi[u + k][2])] = 1;
    function libero(x, y, z) {
      if (x < 0 || y < 0 || x >= m.lati[z] || y >= m.lati[z]) return false;
      var i = indice(m, x, y, z), c = m.g[i];
      return !!qui[i] || (acqua ? c === ACQUA : c > CHIUSA && c < PALUDE && m.auto[i] !== 1);
    }
    function retta(p, q) {
      var dx = q[0] - p[0], dy = q[1] - p[1], l = Math.max(Math.abs(dx), Math.abs(dy)), x = p[0], y = p[1], z = p[2];
      if (!l || (dx && dy && Math.abs(dx) !== Math.abs(dy))) return false;
      dx /= l; dy /= l;
      for (; l > 0; l--, x += dx, y += dy) {
        if (!libero(x + dx, y + dy, z) || (dx && dy && !libero(x + dx, y, z) && !libero(x, y + dy, z))) return false;
      }
      return true;
    }
    for (k = 1; k <= n; k++) {
      meglio[k] = null;
      for (j = 0; j < k; j++) {
        if (meglio[j] && meglio[j][0] < RETTE && (!meglio[k] || meglio[j][0] + 1 < meglio[k][0]) && retta(passi[u + j], passi[u + k])) meglio[k] = [meglio[j][0] + 1, j];
      }
    }
    if (!meglio[n]) return null;
    var fuori = [];
    for (k = n; k > 0; k = j) {
      j = meglio[k][1];
      var a0 = passi[u + j], a1 = passi[u + k];
      fuori.unshift([verso(a1[0] - a0[0], a1[1] - a0[1]), Math.max(Math.abs(a1[0] - a0[0]), Math.abs(a1[1] - a0[1]))]);
    }
    return fuori;
  }

  // nomi: { luoghi: [{nome, x, y, z}], stanze: [strade.json, gia' filtrate], meta: 'nella stanza…', partenza: '' }
  // rende [{ testo, x, y, z }]: una frase per tappa, col punto da mostrare sulla carta
  function racconta(m, passi, nomi, sa) {
    var frasi = [], n = passi.length, dati = m.dati, detti = {};
    if (n < 2) return frasi;
    sa = sa || {};
    function stanzaDi(p) {
      return (nomi.stanze || []).filter(function (s) { return s.punto[2] === p[2] && dentro(s.riquadro, p); })[0] || null;
    }
    function classe(k) { return m.g[indice(m, passi[k][0], passi[k][1], passi[k][2])]; }
    function porta(k) { return m.porte[indice(m, passi[k][0], passi[k][1], passi[k][2])]; }
    function saracinesca(k) {
      var p = passi[k];
      return dati.saracinesche.filter(function (s) { return s[4] && s[0] === p[0] && s[1] === p[1] && s[2] === p[2]; })[0];
    }
    // un campo di energia ancora acceso
    function campo(k) {
      var p = passi[k];
      return (dati.campi || []).filter(function (c) { return c[0] === p[0] && c[1] === p[1] && c[2] === p[2] && !(c[3] && sa.spenti && sa.spenti[c[3] + ',' + c[2]]); })[0];
    }
    function ponte(k) {
      var p = passi[k], q = -1;
      dati.ponti.forEach(function (r, i) { if (r[4] === p[2] && dentro(r, p)) q = i; });
      return q;
    }
    function ponticello(k) {
      var p = passi[k], q = -1;
      dati.passerelle.forEach(function (r, i) { if (r[4] === p[2] && dentro(r, p)) q = i; });
      return q;
    }
    function aggiungi(testo, k) { frasi.push({ testo: maiuscola(testo) + '.', x: passi[k][0], y: passi[k][1], z: passi[k][2] }); }
    // un comando (leva o argano) si trova: nella stanza che ha un nome, o in quella direzione
    function doveSta(c, k) {
      var s = (nomi.stanze || []).filter(function (r) { return r.punto[2] === c[2] && c[0] >= r.riquadro[0] - 1 && c[0] <= r.riquadro[2] + 1 && c[1] >= r.riquadro[1] - 1 && c[1] <= r.riquadro[3] + 1; })[0];
      if (s) return s['in'] + (s.nota && !detti[s.id] ? (detti[s.id] = 1, ' (' + s.nota + ')') : '');
      return 'a ' + quanti(Math.max(Math.abs(c[0] - passi[k][0]), Math.abs(c[1] - passi[k][1]))) + ' verso ' + verso(c[0] - passi[k][0], c[1] - passi[k][1]);
    }
    // il comando sta oltre l'ostacolo, nel verso in cui si cammina: chi arriva da fuori non lo puo' usare
    function oltre(c, k) { return (c[0] - passi[k][0]) * (passi[k][0] - passi[k - 1][0]) + (c[1] - passi[k][1]) * (passi[k][1] - passi[k - 1][1]) > 0; }
    // il tratto libero fra due fatti: direzione, passi, che cosa si incontra
    function tratto(i0, i1, coda) {
      var lungo = i1 - i0;
      if (lungo < 1) { if (coda) aggiungi(coda, i1); return; }
      var pezzi = svolte(passi, i0, i1, lungo > 400 ? 5 : lungo > 60 ? 4 : lungo > 25 ? 3 : 2), unita = [];
      for (var q = 1; q < pezzi.length; q++) {
        var u = pezzi[q - 1], v = pezzi[q], p0 = passi[u], p1 = passi[v], strada = 0, palude = 0, fuoco = 0, sposta = 0, acqua = 0;
        for (var k = u + 1; k <= v; k++) {
          var c = classe(k);
          if (c === 1) strada++; else if (c === PALUDE) palude++; else if (c === FUOCO) fuoco++; else if (c === SPOSTABILE) sposta++; else if (c === ACQUA || (c === RIVA && inBarca)) acqua++;
        }
        var t = { u: u, v: v, verso: verso(p1[0] - p0[0], p1[1] - p0[1]), passi: v - u, note: [], strada: p1[2] === 0 && strada / (v - u) > 0.6 && v - u > 15, acqua: acqua > (v - u) / 2 };
        if (palude > 2) t.note.push('attraverso una palude, che avvelena');
        if (fuoco) t.note.push('badando al fuoco e alle trappole');
        if (sposta) t.note.push('spostando ciò che ingombra il passaggio');
        // il posto con un nome piu' vicino alla via, se non e' quello da cui si parte o a cui si va
        var visto = null, quanto = 14;
        if (v - u > 20) (nomi.luoghi || []).forEach(function (l) {
          if (l.z !== p1[2] || detti['l' + l.nome] || l.nome === nomi.nomeMeta) return;
          if (Math.max(Math.abs(l.x - passi[0][0]), Math.abs(l.y - passi[0][1])) < 40 || Math.max(Math.abs(l.x - passi[n - 1][0]), Math.abs(l.y - passi[n - 1][1])) < 25) return;
          for (var k = u + 3; k <= v; k += 3) {
            var e = Math.max(Math.abs(l.x - passi[k][0]), Math.abs(l.y - passi[k][1]));
            if (e < quanto) { quanto = e; visto = l; }
          }
        });
        if (visto) { detti['l' + visto.nome] = 1; t.note.push('passando ' + vicino(visto)); }
        // due pezzi di fila nella stessa direzione sono uno solo
        var su = unita[unita.length - 1];
        if (su && su.verso === t.verso && su.acqua === t.acqua) {
          su.v = v; su.passi += t.passi; su.strada = su.strada && t.strada;
          t.note.forEach(function (x) { if (su.note.indexOf(x) < 0) su.note.push(x); });
        } else unita.push(t);
      }
      unita.forEach(function (t, q) {
        var ultimo = q === unita.length - 1, corto = t.passi <= 2 && unita.length === 1;
        // «a sud per 5 passi, a sud-ovest per 3» si segue contando; se la linea dritta non e' libera e' solo «verso sud-ovest»,
        // e la prima volta si dice di guardare il disegno
        var dritte = rette(m, passi, t.u, t.v, t.acqua), dove = !dritte ? 'verso ' + t.verso + ' per ' + quanti(t.passi) :
          dritte.map(function (d, i) { return a(d[0]) + ' per ' + (dritte.length === 1 ? quanti(d[1]) : i ? (d[1] === 1 ? 'uno' : d[1]) : d[1] === 1 ? 'un passo' : d[1] + ' passi'); }).join(', ');
        if (!dritte && !(t.strada && !t.acqua) && !detti.linea) { detti.linea = 1; dove += ', seguendo la linea sulla carta'; }
        var frase = corto && coda ? '' : (t.acqua ? 'fate rotta ' : q ? 'proseguite ' : 'andate ') + dove + (t.strada && !t.acqua ? ', lungo la strada' : '') +
          (t.note.length ? ', ' + t.note.join(' e ') : '');
        if (ultimo && coda) frase = frase ? frase + ', poi ' + coda : coda;
        aggiungi(frase, t.v);
      });
    }

    var da = 0, qui = stanzaDi(passi[0]), k, inBarca = barca(0);
    for (k = 1; k < n; k++) {
      var p = passi[k], prima = passi[k - 1], pt = porta(k), sr = saracinesca(k), pl = ponte(k), pn = ponticello(k), coda = '';
      // un altro livello: la scala, la grotta, la buca
      if (p[2] !== prima[2]) {
        var ps = m.passaggi[indice(m, prima[0], prima[1], prima[2])], tipo = ps ? ps.tipo : 2, giu = p[2] > prima[2];
        coda = tipo === 0 ? 'scendete per la scala a pioli' : tipo === 1 ? 'salite per la scala a pioli' : tipo === 3 ? 'calatevi nella buca' :
          giu ? 'entrate nella grotta' : 'uscite dalla grotta';
        tratto(da, k - 1, coda);
        da = k; qui = stanzaDi(p);
        continue;
      }
      if (barca(k) !== inBarca) {
        inBarca = !inBarca;
        tratto(da, inBarca ? k - 1 : k, inBarca ? 'salite su una ' + (basta(k) ? 'nave o su una scialuppa' : 'scialuppa o su una zattera') : 'sbarcate');
        da = k;
        continue;
      }
      if (sr) {
        var alzata = sa.alzate && sa.alzate[sr[3] + ',' + sr[2]], leva = dati.leve.filter(function (l) { return l[3] === sr[3] && l[2] === sr[2] && !l[4]; })[0];
        tratto(da, k - 1, alzata ? 'passate sotto la saracinesca' :
          sr[3] === CASTELLO_LEVA && sr[2] === 0 && leva && oltre(leva, k) ? 'passate sotto la saracinesca: se è calata, la leva è dall\'altra parte, ' + doveSta(leva, k) : 'alzate la saracinesca' + (leva ? ': la leva è ' + doveSta(leva, k) : ''));
        da = k;
        continue;
      }
      var cp = campo(k);
      if (cp) {
        var quanto = Infinity, scatto = null;
        if (cp[3]) dati.leve.forEach(function (l) {
          var e = Math.max(Math.abs(l[0] - p[0]), Math.abs(l[1] - p[1]));
          if (l[4] && l[3] === cp[3] && l[2] === cp[2] && e < quanto) { quanto = e; scatto = l; }
        });
        tratto(da, k - 1, cp[3] ? 'passate dove ora c\'è un campo elettrico: lo spegne ' + (scatto ? 'l\'interruttore ' + doveSta(scatto, k) : 'un interruttore') :
          'togliete il campo protettivo con l\'incantesimo «Dissolvi campo», e passate');
        da = k;
        continue;
      }
      if (pt) {
        var va = pt[4] === 0 ? (p[1] > prima[1] ? 'sud' : 'nord') : (p[0] > prima[0] ? 'est' : 'ovest');
        var poi = passi[Math.min(k + 1, n - 1)], st = stanzaDi(poi) || stanzaDi(p), fuori = pt[6] && ((pt[6] === 1) === (va === 'nord' || va === 'ovest'));
        var nome = pt[3] === SEGRETA ? 'la porta segreta' : pt[3] === A_CHIAVE ? 'la porta chiusa a chiave' : pt[3] === MAGICA ? 'la porta sigillata dalla magia' : 'la porta';
        coda = delRe(pt) ? 'passate la porta ' + a(va) + ', che si apre con la chiave di Lord British' : pt[3] >= A_CHIAVE ? 'passate per ' + nome + ' ' + a(va) : pt[6] ? (fuori ? 'uscite all\'aperto dalla porta ' : 'entrate dalla porta ') + (fuori ? a(va) : 'che guarda ' + a({ sud: 'nord', nord: 'sud', est: 'ovest', ovest: 'est' }[va])) :
          'passate la porta ' + a(va);
        if (st && st !== qui && k < n - 2 && st.a !== nomi.meta) coda += ': siete ' + st['in'];
        tratto(da, k - 1, coda);
        qui = st || null; da = k;
        continue;
      }
      if (pl >= 0 && ponte(k - 1) !== pl) {
        var argani = dati.argani.filter(function (r) { return r[3] === pl; }), calato = sa.calati && sa.calati[pl];
        coda = calato ? 'passate il ponte levatoio' :
          argani.length && oltre(argani[0], k) ? 'passate il ponte levatoio: se è alzato, l\'argano è dall\'altra parte, ' + doveSta(argani[0], k) : 'calate il ponte levatoio' + (argani.length ? ' con l\'argano, ' + doveSta(argani[0], k) + ',' : '') + ' e attraversatelo';
        tratto(da, k - 1, coda);
        while (k + 1 < n && ponte(k + 1) === pl) k++;
        da = k;
        continue;
      }
      if (pn >= 0 && !inBarca && ponticello(k - 1) !== pn) {
        var f = k;
        while (f + 1 < n && ponticello(f + 1) === pn) f++;
        if (f > k && f + 1 < n && !inAcqua(f + 1)) { tratto(da, k - 1, 'passate il ponte ' + a(verso(passi[f][0] - p[0], passi[f][1] - p[1]))); da = f; }
        k = f;
      }
    }
    function inAcqua(q) { return classe(q) === ACQUA; }
    // sulla riva si resta in barca solo se si torna in acqua prima di toccare terra
    function barca(q) {
      if (classe(q) === ACQUA) return true;
      if (classe(q) !== RIVA || !q || !inBarca) return false;
      while (q < n && classe(q) === RIVA) q++;
      return q < n && classe(q) === ACQUA;
    }
    // una nave non passa dalle rive: per un fiume serve una scialuppa
    function basta(q) {
      for (; q < n && (classe(q) === ACQUA || classe(q) === RIVA); q++) if (classe(q) === RIVA) { while (q < n && classe(q) === RIVA) q++; return q >= n || classe(q) !== ACQUA; }
      return true;
    }
    if (da < n - 1) tratto(da, n - 1, '');
    return frasi;
  }

  radice.U6Strade = { apri: apri, trova: trova, racconta: racconta, acque: acque, sapere: sapere, indice: indice, casella: casella, libera: libera, ricerca: ricerca, aperture: aperture, COSTI: COSTI, versione: 1 };

  // --- il worker ----------------------------------------------------------------------------------------------------
  // { tipo: 'apri', dati } -> { tipo: 'pronto' }; { tipo: 'strada', n, chi: { da, a, persona, stato, tutto }, nomi } ->
  // { tipo: 'strada', n, esito, passi, frasi, acqua: [[dal passo, al passo]], ms }
  if (typeof WorkerGlobalScope !== 'undefined' && radice instanceof WorkerGlobalScope) {
    var mondo = null;
    radice.addEventListener('message', function (e) {
      var d = e.data;
      try {
        if (d.tipo === 'apri') { mondo = apri(d.dati); radice.postMessage({ tipo: 'pronto' }); return; }
        if (d.tipo !== 'strada' || !mondo) return;
        var t = Date.now(), sa = d.chi.sa || sapere(mondo, d.chi.stato, d.chi.tutto);
        var r = trova(mondo, { da: d.chi.da, a: d.chi.a, persona: d.chi.persona, sa: sa });
        r.frasi = r.passi && r.passi.length ? racconta(mondo, r.passi, d.nomi || {}, sa) : [];
        r.acqua = r.passi && r.esito !== 'piedi' ? acque(mondo, r.passi) : [];
        r.tipo = 'strada'; r.n = d.n; r.ms = Date.now() - t;
        radice.postMessage(r);
      } catch (err) {
        radice.postMessage({ tipo: 'errore', n: d.n, testo: String(err && err.message || err) });
      }
    });
  }
})(typeof self !== 'undefined' ? self : globalThis);
