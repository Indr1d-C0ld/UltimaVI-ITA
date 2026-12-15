/* Il cielo dal vivo della testata (PROGETTO_F5.md 5.3): la striscia di sole e lune del gioco e la riga di data,
   dallo stato che il gioco scrive in privato/vivo.json (api.php?azione=vivo: ora, data, z, timer).
   Il disegno e' quello di ScummVM, scummvm-it/engines/ultima/nuvie/views/sun_moon_strip_widget.cpp (righe 44-152),
   con le correzioni della critica: la volta della caverna solo ai livelli 1-4 (al 5, la Terra dei Gargoyle, il
   gioco mostra la superficie); l'eclissi e' il timer 15 (weather.cpp, is_eclipse); un'eclissi fuori dalle ore
   5-19 non disegna il sole invece di leggere fuori dalla tabella delle posizioni.
   Le tessere vengono dal foglio ridotto assets/u6/icone.png (gruppo 'cielo' di icone.json). */
(function () {
  'use strict';

  // posizioni in cielo rispetto al widget (skypos, sun_moon_strip_widget.cpp:99-115), in pixel di gioco: la 0 e'
  // l'alba a est, a destra; la 14 il tramonto a ovest
  var POS = [[120, 6], [112, 3], [104, 1], [96, -1], [88, -2], [80, -3], [72, -4], [64, -4], [56, -4], [48, -3],
    [40, -2], [32, -1], [24, 1], [16, 3], [8, 6]];
  var FASE_TRAMMEL = 1.75, MODULO_FELUCCA = Math.round(1.1666666666666667 * 8);   // nuvie_defs.h:100-101 (9)
  // il canvas copre x 8..152 (la terra) e y -4..16 (il sole piu' alto sta 4 pixel sopra la striscia)
  var X0 = 8, Y0 = -4, LARGO = 144, ALTO = 20;
  var INTERVALLO = 20000;   // ogni quanto si richiede lo stato dal vivo, a pagina visibile

  // Gli astri da disegnare: [{ tessera, x, y, alto }] in pixel di gioco rispetto al widget. giorno 1-28, ora 0-23.
  function astri(giorno, ora, eclissi) {
    var a = [], p;
    var metti = function (t, pos) {
      if (pos < 0 || pos > 14) return;      // fuori dalle ore 5-19: sotto l'orizzonte (e, per l'eclissi, niente errore)
      a.push({ tessera: t, x: POS[pos][0], y: POS[pos][1], alto: POS[pos][1] === 6 ? 10 : 16 });
    };
    // display_sun: il sole eclissato, arancione all'alba e al tramonto, giallo di giorno
    if (eclissi) metti(363, ora - 5);
    else if (ora === 5 || ora === 19) metti(361, ora - 5);
    else if (ora > 5 && ora < 19) metti(362, ora - 5);
    if (!eclissi) {
      // display_moons: Trammel parte un'ora avanti al sole, Felucca un'ora indietro; 3 posizioni per fase
      var fa = Math.round((giorno - 1) / FASE_TRAMMEL) % 8;
      p = (ora + 1 + 3 * fa) % 24;
      if (p >= 5 && p <= 19) metti(fa === 0 ? 584 : 584 + (8 - fa), p - 5);
      var fb = (giorno - 1) % MODULO_FELUCCA - 1;
      fb = fb >= 0 ? fb : 0;
      p = (ora - 1 + 3 * fb) % 24;          // a mezzanotte fa -1: in C 255, qui -1, e in nessuno dei due si disegna
      if (p >= 5 && p <= 19) metti(fb === 0 ? 584 : 584 + (8 - fb), p - 5);
    }
    return a;
  }

  // "7-04-0161" e "08:10" -> { mese, giorno, anno, ora, minuti }
  function leggiData(stato) {
    var d = /^(\d+)-(\d+)-(\d+)$/.exec(stato && stato.data || ''), o = /^(\d+):(\d+)/.exec(stato && stato.ora || '');
    if (!d || !o) return null;
    return { mese: +d[1], giorno: +d[2], anno: +d[3], ora: +o[1], minuti: +o[2] };
  }

  var foglio = null, pronto = null;
  function carica() {
    if (!pronto) {
      pronto = new Promise(function (ok, ko) {
        foglio = new Image();
        foglio.onload = function () { ok(foglio); };
        foglio.onerror = ko;
        foglio.src = U6.immagine('icone');   // con la versione, come in base.css
      });
    }
    return pronto;
  }

  function blit(ctx, n, x, y, alto) {
    var pos = U6.icone()[n];
    if (!pos) return;
    ctx.drawImage(foglio, pos[0], pos[1], 16, alto || 16, x - X0, y - Y0, 16, alto || 16);
  }

  // Disegna la striscia nel canvas (144x20, un pixel per pixel di gioco: lo ingrandisce il CSS a pixel interi).
  // z: 0 e 5 superficie, 1-4 la volta della caverna (sun_moon_strip_widget.cpp:50-53)
  function disegna(canvas, giorno, ora, z, eclissi) {
    return carica().then(function () {
      var ctx = canvas.getContext('2d'), i;
      canvas.width = LARGO; canvas.height = ALTO;
      ctx.imageSmoothingEnabled = false;
      ctx.clearRect(0, 0, LARGO, ALTO);
      if (z >= 1 && z <= 4) {
        // display_dungeon_strip: 372, sette volte 373 e 374, che si sovrappone di mezza tessera all'ultima
        blit(ctx, 372, 8, 0);
        for (i = 1; i < 8; i++) blit(ctx, 373, 8 + i * 16, 0);
        blit(ctx, 374, 8 + 7 * 16 + 8, 0);
      } else {
        // prima gli astri, poi la terra sopra: sole e lune tramontano dietro le colline
        astri(giorno, ora, eclissi).forEach(function (a) { blit(ctx, a.tessera, a.x, a.y, a.alto); });
        for (i = 0; i < 9; i++) blit(ctx, 352 + i, 8 + i * 16, 0);
      }
    });
  }

  // la descrizione per chi non vede il canvas
  function descrivi(d, z, eclissi) {
    var quando = U6.dataGioco(d.mese + '-' + d.giorno + '-' + d.anno, d.ora + ':' + String(d.minuti).padStart(2, '0'));
    if (z >= 1 && z <= 4) return 'Sottoterra, ' + quando + ': sopra c\'è la volta della caverna';
    var a = astri(d.giorno, d.ora, eclissi), sole = a.filter(function (x) { return x.tessera >= 361 && x.tessera <= 363; })[0];
    var lune = a.length - (sole ? 1 : 0), parti = [];
    if (eclissi && sole) parti.push('eclissi di sole');
    else if (sole) parti.push('il sole ' + (sole.x >= 88 ? 'a est' : sole.x >= 48 ? 'alto' : 'a ovest'));
    else parti.push('notte');
    if (lune === 2) parti.push('Trammel e Felucca in cielo'); else if (lune === 1) parti.push('una luna in cielo');
    return 'Il cielo di Britannia, ' + quando + ': ' + parti.join(', ');
  }

  // la riga di data del gioco, "%2u-%02u-%04u" (game_clock.cpp:292-296); il vento solo se lo stato lo porta,
  // con la codifica di OBJLIST (obj_list.h:70-78) e le lettere della traduzione (scummvm_extra.po, "compass")
  var VENTI = { 0: 'N', 1: 'NE', 2: 'E', 3: 'SE', 4: 'S', 5: 'SO', 6: 'O', 7: 'NO', 255: 'C' };
  function rigaData(d, vento) {
    var r = (d.mese < 10 ? ' ' : '') + d.mese + '-' + String(d.giorno).padStart(2, '0') + '-' + String(d.anno).padStart(4, '0');
    if (vento != null && VENTI[vento] !== undefined) r += ' Vento:' + VENTI[vento];
    return r;
  }

  var ultimo = '';
  // Mostra uno stato (quello di api.php?azione=vivo, o l'ultimo noto); vivo: se il gioco e' acceso adesso.
  function aggiorna(stato, vivo) {
    var riga = U6.el('riga-data'), canvas = U6.el('cielo'), d = leggiData(stato);
    if (!riga || !canvas) return;
    if (!d) {
      if (!riga.hidden || !canvas.hidden) { riga.hidden = true; canvas.hidden = true; U6.adattaTestata(); }
      return;
    }
    var z = +stato.z || 0, eclissi = !!(stato.timer && +stato.timer[15] > 0);
    var firma = [d.mese, d.giorno, d.anno, d.ora, d.minuti, z, eclissi, stato.vento, !!vivo].join('|');
    if (firma === ultimo) return;
    ultimo = firma;
    var esteso = U6.dataGioco(stato.data, d.ora + ':' + String(d.minuti).padStart(2, '0'));
    var nota = vivo ? '' : ' (ultimo stato noto: il gioco non è acceso)';
    riga.textContent = '';
    var vista = document.createElement('span'), detta = document.createElement('span');
    vista.textContent = rigaData(d, stato.vento);
    vista.setAttribute('aria-hidden', 'true');
    detta.className = 'nascosto';
    detta.textContent = 'In Britannia: ' + esteso + nota;
    riga.appendChild(vista);
    riga.appendChild(detta);
    riga.title = esteso + nota;
    riga.classList.toggle('spento', !vivo);
    riga.hidden = false;
    canvas.setAttribute('aria-label', descrivi(d, z, eclissi) + nota);
    canvas.title = esteso + nota;
    var prima = canvas.hidden;
    disegna(canvas, d.giorno, d.ora, z, eclissi).then(function () { canvas.hidden = false; }, function () { canvas.hidden = true; })
      .then(function () { if (canvas.hidden !== prima) U6.adattaTestata(); });   // la barra ha un pezzo in piu' (o in meno)
  }

  // Onda 1: il cronista e' vivo? A gioco acceso, al piu' una volta al minuto, si chiede api.php?azione=salute (il
  // battito privato/cronista.stato di cronista.py); se due volte di fila il cronista non da' segni di vita mentre il
  // gioco va, un avviso discreto in basso lo dice (si gioca, ma il diario non si aggiorna). A gioco spento, o con un
  // cronista che non scrive il battito (piu' vecchio), niente avviso
  var CRONISTA_OGNI = 60000, cronistaProssimo = 0, cronistaMuto = 0;
  function avvisoCronista(testo, titolo) {
    var a = U6.el('avviso-cronista');
    if (!testo) { if (a) a.hidden = true; return; }
    if (!a) {
      a = document.createElement('p');
      a.id = 'avviso-cronista';
      a.className = 'avviso-cronista';
      a.setAttribute('role', 'status');
      document.body.appendChild(a);
    }
    a.textContent = testo;
    a.title = titolo || '';
    a.hidden = false;
  }
  function controllaCronista(attivo) {
    if (!attivo) { cronistaMuto = 0; avvisoCronista(''); return; }
    if (Date.now() < cronistaProssimo) return;
    cronistaProssimo = Date.now() + CRONISTA_OGNI;
    U6.api('salute').then(function (s) {
      var c = s && s.cronista;
      if (!c || !c.battito || c.vivo !== false) { cronistaMuto = 0; avvisoCronista(''); return; }
      if (++cronistaMuto < 2) { cronistaProssimo = 0; return; }   // si riprova al giro dopo, prima di dirlo
      avvisoCronista('Il cronista non risponde: il gioco è acceso, ma il diario non si aggiorna.',
        (s.problemi || []).join('; ') + '. Chiudete e riaprite il gioco con ./avvia.sh.');
    }).catch(function () { /* senza l'azione salute (un sito piu' vecchio) nessun avviso */ });
  }

  var timer = 0;
  function interroga() {
    clearTimeout(timer);
    U6.api('vivo').then(function (r) {
      if (r && r.stato) {
        U6.scrivi('cielo', { stato: { ora: r.stato.ora, data: r.stato.data, z: r.stato.z, timer: r.stato.timer, vento: r.stato.vento } });
        aggiorna(r.stato, !!r.attivo);
        document.dispatchEvent(new CustomEvent('u6:vivo', { detail: r }));
      } else if (r && !r.riprova) {
        // nessuno stato sul server: si resta sull'ultimo noto a questo browser, o su niente
        var c = U6.leggi('cielo', null);
        aggiorna(c && c.stato, false);
      }
      // se il gioco e' acceso, anche senza stato (U6.giro rallenta i giri delle pagine a gioco spento: onda 1, D4)
      if (r && !r.riprova) {
        document.dispatchEvent(new CustomEvent('u6:gioco', { detail: { attivo: !!(r.stato && r.attivo) } }));
        controllaCronista(!!(r.stato && r.attivo));
      }
    }).catch(function () { /* rete o sessione: si riprova al giro dopo */ }).then(function () {
      if (!document.hidden) timer = setTimeout(interroga, INTERVALLO);
    });
  }

  function avvia() {
    if (!U6.el('cielo')) return;
    var c = U6.leggi('cielo', null);
    if (c && c.stato) aggiorna(c.stato, false);   // subito l'ultimo noto, poi quello del server
    interroga();
    document.addEventListener('visibilitychange', function () { if (!document.hidden) interroga(); else clearTimeout(timer); });
  }

  U6.cielo = { astri: astri, disegna: disegna, aggiorna: aggiorna, rigaData: rigaData };
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', avvia); else avvia();
}());
