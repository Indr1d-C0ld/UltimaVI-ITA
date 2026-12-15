/* Le lune e i portali lunari (PROGETTO_F5.md 6.2, proposta 1, con le correzioni di studio/critica_meccaniche.md,
   proposta 1). Contratto F5.4 (agente ASTRONOMO), caricato da index.php dopo comune.js:
     U6.Lune.stato(data, ora[, pietre])
                                              -> { trammel: {fase,…}, felucca: {fase,…}, prevale: 'trammel'|'felucca',
                                                 pietra: 0-7 o null, santuario, dove, portata, spostata, aperti, pari,
                                                 minuto, mezze, … }
     U6.Lune.calendario(data, ora, giorni[, opzioni])
                                              -> le finestre dei portali lunari da quell'ora per tanti giorni di gioco
     U6.Lune.pannello(el, vivo)               -> il pannello «Lune» dentro el (le lune del momento, dove porta adesso un
                                                 portale lunare, le pietre lunari, il calendario dei prossimi sette giorni)
   ora e' "21:10", "21" o 21: i minuti contano solo quando le due lune sono alla stessa distanza dallo zenit (vedi
   sotto); senza minuti vale l'ora intera.
   I calcoli sono quelli del motore, portati riga per riga dal C++ di Nuvie della nostra ScummVM (N: =
   scummvm-it/engines/ultima/nuvie/; numeri di riga del 1/10/2026: le patch li spostano, il nome della funzione resta):
   - fasi: moongate_stone_now (N:usecode/u6_usecode.cpp:155-176, che U6UseCode::enter_moongate e look_clock chiamano;
     fino alla F5.5 il conto stava dentro enter_moongate), uguali a Weather::is_moon_visible (N:core/weather.cpp:
     158-179) e a SunMoonStripWidget::display_moons (N:views/sun_moon_strip_widget.cpp:135-152), con TRAMMEL_PHASE
     1,75 e FELUCCA_PHASE 1,1666… (N:core/nuvie_defs.h:100-101). Le fasi vengono dal giorno DEL MESE, 1-28
     (GameClock::inc_day, N:core/game_clock.cpp:221-234: dopo il 28 viene l'1 del mese dopo): Trammel fa due giri
     esatti al mese; Felucca ha le fasi 1-7 lunghe un giorno e la 0 lunga due, tre al cambio di mese;
   - all'ora 0 Felucca in fase 0 fa (0 - 1) % 24 = -1 in C, che nell'uint8 diventa 255: la sua distanza dallo zenit e'
     243 e vince Trammel. Qui: (ora - 1 + 3 * fase) % 24, e sotto zero + 256 (critica_meccaniche.md, proposta 1);
   - a pari distanza dallo zenit decide il minuto (sotto). Nuvie, cioe' ScummVM senza la nostra
     patch, faceva vincere sempre Felucca: il test era absTrammel < absFelucca. L'andata a capo delle 0 cambierebbe la
     luna che prevale in un caso solo, il 1 del mese alle 0 (posizioni 1 e 255), quando nessuna luna e' in cielo e i
     portali sono chiusi;
   - la destinazione e' la pietra di indice (8 - fase) % 8, Weather::get_moonstone (N:core/weather.cpp:71-77), cioe'
     moonstone_get_loc(indice + 1) di Lua (devtools/create_ultima/files/ultima6/scripts/u6/init.lua:555-559): 0
     l'Onesta', … 7 l'Umilta' (il fotogramma della pietra, set_moonstone di use_moonstone). La pietra ha lo stesso
     disegno della luna in quella fase (tessere 584-591, sun_moon_strip_widget.cpp:138 e 145): il portale porta alla
     pietra che somiglia alla luna piu' alta. Nuvie chiedeva get_moonstone(8 - fase): con la fase 0 era fuori limite,
     il portale lasciava dove si era e la pietra dell'Onesta' non era mai una destinazione;
   - la pietra portata con se' vale (0,0,0): il portale lascia dove si e' (u6_usecode.cpp:2893-2895), e su di lei
     non si apre nessun portale (update_moongates salta le pietre con x 0); una pietra sepolta altrove porta dove sta
     (use_moonstone, set_moonstone);
   - i portali lunari stanno sulle pietre posate finche' c'e' in cielo almeno una luna (posizione 5-19,
     is_moon_visible): li mette e li toglie update_moongates di Lua (init.lua:561-575) a ogni cambio d'ora
     (GameClock::inc_hour, N:core/game_clock.cpp:202-218); si entra solo in gruppo e mai da un veicolo
     (enter_moongate, u6_usecode.cpp:2827-2836). Con tutte e otto le pietre nello zaino (il Cubo del Vortice le vuole
     tutte, U6UseCode::use_vortex_cube) non c'e' nessun portale lunare.
   La regola e' quella del gioco originale, che la nostra ScummVM segue dal 1° ottobre 2026 (moongate_stone_now; prove
   nel gioco in studio/COMODITA.md). Le prove sul gioco originale, su una copia di build/ul6 col salvataggio fornito
   riscritto nell'ora e nel luogo (la compagnia davanti al portale della Compassione): la P8 del 30/09/2026 (sette casi
   a :32 e :37, arrivo letto dalla memoria del gioco) e la revisione dei calcoli dello stesso giorno (nove casi fra le
   :00 e le :45, arrivo letto dall'OBJLIST salvato). L'originale fa diversamente da Nuvie in due punti, che la nostra
   ScummVM ha corretto, e ne ha un terzo suo, che qui vale solo se lo si chiede:
   - con la fase 0 il portale porta alla pietra dell'Onesta' (15 luglio alle 10:32, Trammel nuova allo zenit: 935,262):
     l'indice e' (8 - fase) % 8, e tutte e otto le pietre sono mete;
   - a pari distanza dallo zenit decide il minuto: fino ai :29 vince la luna che tramonta (posizione maggiore di 12),
     dai :30 quella che sale (minore di 12), come se le lune si muovessero dentro l'ora. L'8 luglio alle 21 (Trammel
     a 10, Felucca a 14) alle 21:00, :16, :23, :27 e :29 si arriva al Valore (Felucca), alle 21:30 e alle 21:32 al
     Sacrificio (Trammel); il 21 luglio alle 6 (Trammel a 16, Felucca a 8) alle 6:00 all'Onore (Trammel), alle 6:32
     all'Umilta' (Felucca); l'11 luglio alle 15:32 (Trammel a 10, Felucca a 14) al Valore (Trammel). Negli altri casi
     le mete sono quelle di Nuvie: il Valore l'8 luglio alle 19:37, il Sacrificio il 15 luglio all'1:32 e il 6 luglio
     all'1:32 (Felucca allo zenit batte Trammel a 11, anche se nella striscia del cielo stanno alla stessa altezza), la
     Giustizia il 9 luglio alle 3:05 e alle 3:45 (con la sola Trammel a 19 il portale c'e' ancora);
   - col modo combattimento acceso nel portale non si entra: si resta sopra, senza messaggio (quattro prove col
     salvataggio fornito, che l'ha acceso: SAVEGAME/OBJLIST 0x1c69 = 1; spento col tasto B il portale funziona).
     Nella nostra ScummVM invece si entra, come ha sempre fatto Nuvie, salvo con la comodita' «Portali in
     combattimento» (portali_combattimento, studio/COMODITA.md) spenta, a mano o con la modalita' purista: allora ci
     si ferma sopra come nell'originale (enter_moongate, u6_usecode.cpp:2889). La scelta la dice vivo.json nel campo
     comodita ({"portali_combattimento": 1 accesa | 0 spenta, …, "purista": 1 | 0}); senza il campo vale quella di
     serie, accesa. I portali rossi in combattimento non cambiano.
   Non provati sull'originale, e qui come in Nuvie: un pari al minuto 0 con le lune a 12 e 13 (se si muovessero di
   continuo alle :00 sarebbero alla stessa distanza), l'apertura e la chiusura dei portali a meta' ora, la meta quando
   la pietra di destinazione e' nello zaino (Nuvie lascia dove si e'), i portali rossi col modo combattimento e
   l'andata a capo delle ore 0 (conta solo il 1 del mese alle 0, coi portali chiusi).
   Le tabelle delle pietre sono quelle di mappa/cronista.py (PIETRE_INIZIALI), i nomi dei santuari quelli di
   dati/luoghi.json. */
(function () {
  'use strict';

  var U6 = window.U6 = window.U6 || {};

  // --- i calcoli del motore ------------------------------------------------------------------------------------
  var TRAMMEL_PHASE = 1.75, FELUCCA_PHASE = 1.1666666666666667;     // N:core/nuvie_defs.h:100-101
  var TESSERA_LUNA = 584;                                            // 584-591, le fasi e le pietre lunari
  var TESSERA_RUNA = 872;                                            // 872-879, le rune delle otto virtu'

  // nearbyint() col modo di arrotondamento di serie (al pari piu' vicino)
  function nearbyint(v) {
    var r = Math.round(v);
    if (Math.abs(v % 1) === 0.5) r = 2 * Math.round(v / 2);
    return r;
  }
  function u8(v) { return v & 0xff; }
  function s8(v) { return (v << 24) >> 24; }

  // le fasi di un giorno del mese (1-28): enter_moongate, u6_usecode.cpp:2726-2728
  //   uint8 phaseTrammel = uint8(nearbyint((day - 1) / TRAMMEL_PHASE)) % 8;
  //   sint8 phaseb = (day - 1) % uint8(nearbyint(FELUCCA_PHASE * 8)) - 1;
  //   uint8 phaseFelucca = (phaseb >= 0) ? phaseb : 0;
  function fasi(giorno) {
    var d = u8(giorno);
    var t = u8(nearbyint((d - 1) / TRAMMEL_PHASE)) % 8;
    var b = s8((d - 1) % u8(nearbyint(FELUCCA_PHASE * 8)) - 1);
    return { trammel: t, felucca: b >= 0 ? b : 0 };
  }

  // le posizioni in cielo (0-23: 5 sorge a est, 12 lo zenit, 19 tramonta a ovest) e la distanza dallo zenit:
  //   uint8 posTrammel = ((hour + 1) + 3 * phaseTrammel) % 24;
  //   uint8 posFelucca = ((hour - 1) + 3 * phaseFelucca) % 24;      l'aritmetica e' fra interi: a ora 0 fa -1 -> 255
  //   uint8 absTrammel = abs(posTrammel - 12);  uint8 absFelucca = abs(posFelucca - 12);
  function posizioni(ora, f) {
    var h = u8(ora);
    var pT = ((h + 1) + 3 * f.trammel) % 24;
    var pF = ((h - 1) + 3 * f.felucca) % 24;          // il % di JavaScript tronca verso lo zero come quello del C
    if (pF < 0) pF += 256;                             // uint8
    pT = u8(pT); pF = u8(pF);
    return { trammel: pT, felucca: pF, distT: u8(Math.abs(pT - 12)), distF: u8(Math.abs(pF - 12)) };
  }

  // la luna e' in cielo (Weather::is_moon_visible: posA >= 5 && posA <= 19)
  function inCielo(pos) { return pos >= 5 && pos <= 19; }

  // la tessera della fase (display_moons: (phase == 0) ? 584 : 584 + (8 - phase), «reverse order in tilelist»)
  function tesseraFase(fase) { return fase === 0 ? TESSERA_LUNA : TESSERA_LUNA + (8 - fase); }

  var NOMI_FASI = ['luna nuova', 'falce crescente', 'primo quarto', 'gibbosa crescente', 'luna piena',
    'gibbosa calante', 'ultimo quarto', 'falce calante'];   // lo schema del Compendio, «0 - New moon … 7 - Crescent waning»
  // «con» e la fase, con l'articolo giusto: «la pietra con la luna nuova», «col primo quarto», «con l'ultimo quarto»
  var CON_FASI = ['con la luna nuova', 'con la falce crescente', 'col primo quarto', 'con la gibbosa crescente',
    'con la luna piena', 'con la gibbosa calante', 'con l’ultimo quarto', 'con la falce calante'];

  // le otto pietre lunari al loro santuario all'inizio del gioco (cronista.py, PIETRE_INIZIALI: SAVEGAME/OBJLIST
  // 0x1c1b), nell'ordine dei fotogrammi della pietra, che e' quello delle virtu' e delle rune 872-879
  var PIETRE_INIZIALI = [[935, 262, 0], [503, 358, 0], [159, 942, 0], [295, 38, 0], [831, 166, 0], [327, 822, 0],
    [23, 22, 1], [919, 934, 0]];
  var VIRTU = ['Onestà', 'Compassione', 'Valore', 'Giustizia', 'Sacrificio', 'Onore', 'Spiritualità', 'Umiltà'];
  // i nomi dei santuari come in dati/luoghi.json
  var SANTUARI = ["Santuario dell'Onestà", 'Santuario della Compassione', 'Santuario del Valore',
    'Santuario della Giustizia', 'Santuario del Sacrificio', "Santuario dell'Onore", 'Santuario della Spiritualità',
    "Santuario dell'Umiltà"];
  var DELLA = ["dell'Onestà", 'della Compassione', 'del Valore', 'della Giustizia', 'del Sacrificio', "dell'Onore",
    'della Spiritualità', "dell'Umiltà"];

  // "7-04-0161", {mese, giorno, anno}, o il solo giorno del mese; "08:10" o un numero
  function leggiData(data) {
    if (data && typeof data === 'object') {
      // il giorno e' obbligatorio (0 o niente: nessuno stato); mese e anno, se mancano, quelli della partita nuova
      return { mese: +data.mese || 7, giorno: data.giorno == null || data.giorno === '' ? NaN : +data.giorno, anno: +data.anno || 161 };
    }
    if (typeof data === 'number') return { mese: 7, giorno: data, anno: 161, soloGiorno: true };
    var m = /^\s*(\d+)-(\d+)-(\d+)\s*$/.exec(data || '');
    return m ? { mese: +m[1], giorno: +m[2], anno: +m[3] } : null;
  }
  function leggiOra(ora) {
    if (typeof ora === 'number') return ora;
    var m = /^\s*(\d+)(?::(\d+))?/.exec(ora == null ? '' : String(ora));
    return m ? +m[1] : NaN;
  }
  // i minuti di "21:10" (0-59); null per l'ora intera ("21" o 21)
  function leggiMinuto(ora) {
    if (typeof ora === 'number') return null;
    var m = /^\s*\d+:(\d+)/.exec(ora == null ? '' : String(ora));
    return m && +m[1] <= 59 ? +m[1] : null;
  }

  // le pietre dove sono (il campo 'pietre' di vivo.json: [x, y, z] per ognuna, (0,0,0) se la si porta con se'); null
  // se non si sa. Una tabella tutta a zero vuol dire che le pietre sono tutte con voi (verso la fine del gioco); la
  // lettura non ancora valida (mentre il gioco carica) la deve togliere chi scrive lo stato per il sito,
  // con la regola del cronista (cronista.py: tutta a zero e nessuna pietra lunare, l'oggetto 73, nell'inventario)
  function pietreValide(pietre) {
    if (!Array.isArray(pietre) || pietre.length !== 8) return null;
    var ok = pietre.every(function (q) { return Array.isArray(q) && q.length === 3 && q.every(function (n) { return isFinite(n); }); });
    return ok ? pietre.map(function (q) { return [+q[0], +q[1], +q[2]]; }) : null;
  }
  function portata(q) { return !q[0] && !q[1] && !q[2]; }
  function spostata(q, i) { return !portata(q) && (q[0] !== PIETRE_INIZIALI[i][0] || q[1] !== PIETRE_INIZIALI[i][1] || q[2] !== PIETRE_INIZIALI[i][2]); }
  function tutteConVoi(pv) { return !!pv && pv.every(portata); }

  // la luna che prevale e la pietra a cui porta il portale; minuto conta solo a pari distanza (null: come fino ai
  // :29)
  function meta(p, f, minuto) {
    // a pari distanza: fino ai :29 la luna che tramonta (posizione > 12), dai :30 quella che sale (< 12). Le due
    // posizioni non sono mai uguali (differiscono di 2 + 3k, mai multiplo di 24): una sta di qua, una di la'
    var vinceT = p.distT < p.distF || (p.distT === p.distF && ((minuto || 0) >= 30 ? p.trammel < 12 : p.trammel > 12));
    var fase = vinceT ? f.trammel : f.felucca;
    return { prevale: vinceT ? 'trammel' : 'felucca', fase: fase, pietra: (8 - fase) % 8 };
  }

  // dove si arriva davvero, con le pietre dove sono: dove (null: il portale lascia dove si e'), portata (la pietra
  // di meta e' con voi), spostata (e' posata lontano dal suo santuario)
  function destinazione(m, pv) {
    var d = { prevale: m.prevale, fase: m.fase, pietra: m.pietra, dove: null, portata: false, spostata: false };
    if (m.pietra === null) return d;
    if (!pv) { d.dove = PIETRE_INIZIALI[m.pietra]; return d; }
    var q = pv[m.pietra];
    if (portata(q)) d.portata = true;
    else { d.dove = q; d.spostata = spostata(q, m.pietra); }
    return d;
  }
  // due mete sono la stessa se si arriva nello stesso punto (o si resta dove si e')
  function chiave(d) { return d.dove ? d.dove.join(',') : 'nessuna'; }

  // Lo stato delle lune e dei portali a quella data e ora, con la meta al minuto dato; in un'ora a pari distanza,
  // mezze: { prima: la meta fino ai :29, dopo: dai :30 } ({prevale, fase, pietra, dove, portata, spostata})
  function stato(data, ora, pietre) {
    var d = leggiData(data), h = leggiOra(ora), mi = leggiMinuto(ora);
    if (!d || !(d.giorno >= 1 && d.giorno <= 28) || !(h >= 0 && h <= 23)) return null;
    var f = fasi(d.giorno), p = posizioni(h, f), pv = pietreValide(pietre);
    var al = function (min) { return destinazione(meta(p, f, min), pv); };
    var t = al(mi), tutte = tutteConVoi(pv);
    var luna = function (nome, fa, pos, dist) {
      return { nome: nome, fase: fa, nomeFase: NOMI_FASI[fa], tessera: tesseraFase(fa), posizione: pos,
        distanza: dist, inCielo: inCielo(pos) };
    };
    var s = {
      giorno: d.giorno, mese: d.mese, anno: d.anno, ora: h, minuto: mi,
      trammel: luna('Trammel', f.trammel, p.trammel, p.distT),
      felucca: luna('Felucca', f.felucca, p.felucca, p.distF),
      prevale: t.prevale,
      fasePrevale: t.fase,
      pietra: t.pietra,
      santuario: t.pietra === null ? null : SANTUARI[t.pietra],
      dove: t.dove,                                    // null: il portale lascia dove si e'
      portata: t.portata,
      spostata: t.spostata,
      pari: p.distT === p.distF,
      // i portali stanno sulle pietre posate solo con una luna in cielo (update_moongates; anche nell'originale: la P8
      // ha trovato il portale alle 10 del 15 luglio, con la sola Trammel nuova in cielo); con tutte le pietre nello
      // zaino non ce n'e' nessuno
      aperti: (inCielo(p.trammel) || inCielo(p.felucca)) && !tutte,
      tutteConVoi: tutte
    };
    if (pv) s.pietre = pv;
    if (s.pari) s.mezze = { prima: al(0), dopo: al(30) };
    return s;
  }

  // il giorno dopo come GameClock::inc_day / inc_month / inc_year (N:core/game_clock.cpp:221-250)
  function domani(d) {
    var n = { mese: d.mese, giorno: d.giorno, anno: d.anno };
    if (n.giorno === 28) {
      n.giorno = 1;
      if (n.mese === 12) { n.mese = 1; n.anno++; } else n.mese++;
    } else n.giorno++;
    return n;
  }

  // le mezz'ore da (giorno, ora intera) per 'giorni' giorni: [{ data: {mese, giorno, anno, ora, minuto: 0|30}, stato }].
  // Le due mezz'ore di un'ora hanno la stessa meta, salvo a pari distanza
  function mezzore(d, h, giorni, pietre) {
    var r = [], g = { mese: d.mese, giorno: d.giorno, anno: d.anno }, i, s0, s30;
    for (i = 0; i < giorni * 24; i++) {
      s0 = stato(g, h + ':00', pietre);
      s30 = s0.mezze ? stato(g, h + ':30', pietre) : s0;
      r.push({ data: { mese: g.mese, giorno: g.giorno, anno: g.anno, ora: h, minuto: 0 }, stato: s0 },
        { data: { mese: g.mese, giorno: g.giorno, anno: g.anno, ora: h, minuto: 30 }, stato: s30 });
      if (h === 23) { h = 0; g = domani(g); } else h++;
    }
    return r;
  }
  function fineMezzora(d) { return { mese: d.mese, giorno: d.giorno, anno: d.anno, ora: d.ora, minuto: d.minuto + 29 }; }

  // i tratti di mezz'ore consecutive coi portali aperti e la stessa meta effettiva
  function finestreDi(unita) {
    var finestre = [], cur = null;
    unita.forEach(function (u) {
      var s = u.stato, k;
      if (!s.aperti) { cur = null; return; }
      k = chiave(s);
      if (cur && cur.chiave === k) {                  // la stessa meta, anche se la luna che la decide cambia
        cur.a = fineMezzora(u.data); cur.ore += 0.5;
        if (cur.lune.indexOf(s.prevale) < 0) cur.lune.push(s.prevale);
        return;
      }
      cur = { chiave: k, pietra: s.dove ? s.pietra : null, santuario: s.dove ? s.santuario : null, dove: s.dove,
        portata: s.portata, spostata: s.spostata, prevale: s.prevale, fase: s.fasePrevale, lune: [s.prevale],
        da: u.data, a: fineMezzora(u.data), ore: 0.5 };
      finestre.push(cur);
    });
    finestre.forEach(function (f) { delete f.chiave; });
    return finestre;
  }

  // Le finestre dei portali lunari da (data, ora intera) per 'giorni' giorni di gioco (di serie 7): ogni finestra e'
  // un tratto di mezz'ore consecutive con i portali aperti e la stessa meta effettiva (pietra null: il portale lascia
  // dove si e', perche' la pietra e' con voi). prevale e fase sono
  // quelle del primo tratto; lune le lune che la decidono nel tratto; ore anche a mezze (9,5).
  // [{ pietra (0-7 o null), santuario, dove, portata, spostata, prevale, fase, lune,
  //    da: {mese, giorno, anno, ora, minuto: 0|30}, a: {…, ora, minuto: 29|59}, ore }]
  // opzioni.ore: invece delle finestre, una voce per ogni ora ({ data, stato, dalle30 }: stato alle :00, dalle30 lo
  // stato dai :30 se e' un altro), anche a portali chiusi; opzioni.pietre come in stato()
  function calendario(data, ora, giorni, opzioni) {
    var d = leggiData(data), h = leggiOra(ora), o = opzioni || {};
    if (!d || !(d.giorno >= 1 && d.giorno <= 28) || !(h >= 0 && h <= 23)) return [];
    giorni = Math.max(1, Math.min(60, Math.floor(+giorni || 7)));
    var unita = mezzore(d, h, giorni, o.pietre), i;
    if (!o.ore) return finestreDi(unita);
    var ore = [];
    for (i = 0; i < unita.length; i += 2) {
      var u = unita[i], v = { data: { mese: u.data.mese, giorno: u.data.giorno, anno: u.data.anno, ora: u.data.ora }, stato: u.stato };
      if (unita[i + 1].stato !== u.stato) v.dalle30 = unita[i + 1].stato;
      ore.push(v);
    }
    return ore;
  }

  // --- il modo combattimento -----------------------------------------------------------------------------------
  // una comodita' della nostra ScummVM dallo stato del gioco (vivo.json, campo comodita: 1 accesa, 0 spenta, e
  // "purista" 1 se e' attiva la modalita' purista; studio/COMODITA.md e TELEMETRIA.md): true, false, o null se lo stato
  // non lo dice
  function comodita(st, chiave) {
    var c = st && st.comodita, v;
    if (!c || typeof c !== 'object' || Array.isArray(c)) return null;
    v = c[chiave];
    if (v === true || v === false) return v;
    return v === 1 || v === '1' ? true : v === 0 || v === '0' ? false : null;
  }
  // col modo combattimento acceso si entra nei portali lunari? Nel gioco originale no: ci si ferma sopra, senza
  // messaggio (prova P8). Nella nostra ScummVM si', salvo con la comodita' «Portali in combattimento»
  // (portali_combattimento) spenta, a mano o con la modalita' purista; senza il campo vale quella di serie, accesa.
  // { entra, nota (la scelta viene dallo stato), purista (true, false o null) }
  function portaliInCombattimento(st) {
    var acc = comodita(st, 'portali_combattimento');
    return { entra: acc !== false, nota: acc !== null, purista: comodita(st, 'purista') };
  }
  // l'avviso col modo combattimento acceso
  function avvisoCombattimento(st) {
    var c = portaliInCombattimento(st), sopra = 'nei portali lunari non si entra, ci si ferma sopra';
    if (!c.entra) {
      return 'Il modo combattimento è acceso e ' + (c.purista === true ? 'la modalità purista ha spento la comodità «Portali in combattimento»' :
        'la comodità «Portali in combattimento» è spenta') + ': come nel gioco originale, ' + sopra + '. Spegnetelo con B.';
    }
    if (c.nota) {
      return 'Il modo combattimento è acceso: nei portali lunari si entra lo stesso, perché la comodità ' +
        '«Portali in combattimento» è accesa. Con la comodità spenta (anche dalla modalità purista) ci si fermerebbe sopra, come nel gioco originale.';
    }
    return 'Il modo combattimento è acceso: nei portali lunari si entra lo stesso, salvo con la comodità ' +
      '«Portali in combattimento» spenta o nella modalità purista, che fanno come il gioco originale: lì ci si ferma sopra.';
  }
  // la regola, sotto le pietre; con lo stato del gioco anche la scelta di adesso
  function fraseCombattimento(st) {
    var c = portaliInCombattimento(st);
    return 'Col modo combattimento acceso il gioco originale non fa entrare nei portali lunari: ci si ferma sopra (prova P8). ' +
      'Qui invece si entra, salvo con la comodità «Portali in combattimento» spenta, a mano o dalla modalità purista' +
      (c.nota ? (c.entra ? ' (adesso è accesa)' : c.purista === true ? ' (adesso è spenta: modalità purista)' : ' (adesso è spenta)') : '') + '.';
  }

  // --- il pannello ---------------------------------------------------------------------------------------------
  var MESI = ['gen', 'feb', 'mar', 'apr', 'mag', 'giu', 'lug', 'ago', 'set', 'ott', 'nov', 'dic'];
  var MESI_LUNGHI = ['gennaio', 'febbraio', 'marzo', 'aprile', 'maggio', 'giugno', 'luglio', 'agosto', 'settembre',
    'ottobre', 'novembre', 'dicembre'];
  var INIZIO = { mese: 7, giorno: 4, anno: 161, ora: 8 };   // la partita nuova: 4 luglio 161, ore 8

  function esc(s) { return U6.esc ? U6.esc(s) : String(s == null ? '' : s).replace(/[&<>"']/g, function (c) { return '&#' + c.charCodeAt(0) + ';'; }); }
  function tessera(n, scala, titolo) { return U6.tesseraHtml ? U6.tesseraHtml(n, scala, titolo) : ''; }
  function livello() { return typeof U6.spoiler === 'function' ? U6.spoiler() : 1; }

  // «del 7», ma «dell'8» e «dell'11» (e «dal»/«dall'»)
  function di(prep, d) { return d.giorno === 8 || d.giorno === 11 ? prep.slice(0, 2) + 'll’' : prep + ' '; }
  function breve(d) { return d.giorno + ' ' + (MESI[d.mese - 1] || d.mese); }
  function lungo(d) { return d.giorno + ' ' + (MESI_LUNGHI[d.mese - 1] || 'mese ' + d.mese) + ' ' + d.anno; }
  function due(n) { return (n < 10 ? '0' : '') + n; }
  function maiuscola(t) { return t.charAt(0).toUpperCase() + t.slice(1); }

  // le ore di un tratto di mezz'ore del giorno [u0, u1) (u = 2 * ora, + 1 dai :30): «ore 12-20», «ore 21», e se il
  // tratto comincia o finisce a meta' ora «ore 12:00-21:29», «ore 21:30-23:59»
  function oreMezze(u0, u1) {
    var a = Math.floor(u0 / 2), b = Math.floor((u1 - 1) / 2);
    if (u0 % 2 === 0 && u1 % 2 === 0) return a === b ? 'ore ' + a : 'ore ' + a + '-' + b;
    return 'ore ' + a + (u0 % 2 ? ':30' : ':00') + '-' + b + ((u1 - 1) % 2 ? ':59' : ':29');
  }
  // una finestra ({da, a} coi minuti) nell'elenco: «8 lug 12-20», «8 lug 21:30-23:59», «8 lug 21 - 9 lug 3»
  function testoFinestra(f) {
    var mezze = f.da.minuto === 30 || f.a.minuto === 29;
    var i = mezze ? f.da.ora + ':' + due(f.da.minuto) : String(f.da.ora), e = mezze ? f.a.ora + ':' + due(f.a.minuto) : String(f.a.ora);
    if (f.da.giorno === f.a.giorno && f.da.mese === f.a.mese) return breve(f.da) + ' ' + (i === e ? i : i + '-' + e);
    return breve(f.da) + ' ' + i + ' - ' + breve(f.a) + ' ' + e;
  }

  // dove sta una luna, a parole, dalla sua posizione 0-23
  function doveLuna(pos) {
    if (!inCielo(pos)) return 'sotto l’orizzonte';
    if (pos <= 6) return 'sorge a est';
    if (pos <= 10) return 'a est';
    if (pos <= 13) return 'allo zenit';
    if (pos <= 17) return 'a ovest';
    return 'tramonta a ovest';
  }

  // fra quante ore la luna sorge (posizione 5) o tramonta (dopo la 19): la posizione avanza di uno ogni ora
  function fraOre(s, chi) {
    var l = s[chi], giorno = { mese: s.mese, giorno: s.giorno, anno: s.anno }, h = s.ora, i, t;
    for (i = 1; i <= 48; i++) {
      if (h === 23) { h = 0; giorno = domani(giorno); } else h++;
      t = stato(giorno, h)[chi];
      if (t.inCielo !== l.inCielo) return { ore: i, ora: h, giorno: giorno };
    }
    return null;
  }

  // la prossima ora in cui i portali si aprono (o si chiudono)
  function prossimoCambio(s) {
    var giorno = { mese: s.mese, giorno: s.giorno, anno: s.anno }, h = s.ora, i, t;
    for (i = 1; i <= 72; i++) {
      if (h === 23) { h = 0; giorno = domani(giorno); } else h++;
      t = stato(giorno, h);
      if (t.aperti !== s.aperti) return { ore: i, ora: h, giorno: giorno };
    }
    return null;
  }

  // la regola delle lune alla stessa distanza dallo zenit, a parole, al minuto dello stato (null: dall'inizio dell'ora)
  function regolaPari(minuto) {
    return minuto >= 30 ? 'a pari distanza, dai :30 vince la luna che sale' : 'a pari distanza, fino ai :29 vince la luna che tramonta';
  }
  // l'ora mostrata e' ancora nella prima mezz'ora (o tutta, senza minuti): in un'ora a pari distanza la meta cambia ai :30
  function primaMezza(s) { return !!s.mezze && !(s.minuto >= 30); }

  // dove porta il portale verso la meta d ({pietra, dove, portata, spostata}), a parole
  function fraseMeta(d, futuro, liv) {
    var porta = futuro ? 'porterà' : 'porta', lascia = futuro ? 'lascerà' : 'lascia';
    if (d.pietra === null) return 'il portale <strong>' + lascia + ' dove si è</strong>.';
    var t = liv === 0 ? 'il portale ' + porta + ' alla pietra lunare che ha il disegno di questa fase' :
      'il portale ' + porta + ' alla <strong>pietra lunare ' + esc(DELLA[d.pietra]) + '</strong>';
    if (d.portata) return t + ', che però è con voi: <strong>' + lascia + ' dove si è</strong>.';
    if (d.spostata && d.dove) {
      var st = U6.Sestante ? U6.Sestante.testo(d.dove[0], d.dove[1], d.dove[2]) : null;
      return t + ', che non è al suo santuario: si arriva dove l’avete posata' + (st ? ' (' + esc(st) + ')' : '') + '.';
    }
    return t + (liv === 0 ? '.' : ', al ' + esc(SANTUARI[d.pietra]) + '.');
  }

  // la frase sul portale: chi prevale e dove porta (futuro: quando i portali si apriranno). In un'ora a pari distanza,
  // prima dei :30, anche la meta dai :30
  function frasePortale(s, futuro) {
    var liv = livello(), mezze = primaMezza(s);
    var t = { prevale: s.prevale, fase: s.fasePrevale, pietra: s.pietra, dove: s.dove, portata: s.portata, spostata: s.spostata };
    var chi = s[t.prevale], altra = s[t.prevale === 'trammel' ? 'felucca' : 'trammel'];
    var testa = mezze ? (futuro ? 'Allora, fino alle ' + s.ora + ':29, prevarrà ' : 'Fino alle ' + s.ora + ':29 prevale ') :
      (futuro ? 'Allora prevarrà ' : 'Prevale ');
    var frase = testa + chi.nome + (chi.distanza === altra.distanza ? ', alla stessa distanza dallo zenit di ' + altra.nome +
      ' (' + regolaPari(s.minuto) + ')' : ', la luna più vicina allo zenit') + ', in ' + chi.nomeFase + ': ' + fraseMeta(t, futuro, liv);
    if (mezze) {
      var dopo = s.mezze.dopo, c2 = s[dopo.prevale];
      frase += ' Dalle ' + s.ora + ':30 prevarrà ' + c2.nome + ', che sale, in ' + c2.nomeFase + ': ' + fraseMeta(dopo, true, liv);
    }
    return frase;
  }

  // il disegno di una luna (o di una pietra lunare, che ha lo stesso: tessere 584-591) a 2x. La luna occupa i 6x6 pixel
  // centrali della tessera (da 5 a 10): a 1x si leggerebbe appena la fase, a 2x e' di 12 pixel di gioco. La tessera
  // intera a 2x sta dentro una finestra piu' piccola che ne mostra il centro (astronomo.css, .lune-disco)
  function disco(n, titolo) { return '<span class="lune-disco">' + tessera(n, 2, titolo) + '</span>'; }

  // il riquadro «adesso» (o l'ora scelta nel pianificatore): le due lune, se i portali sono aperti e dove portano;
  // chiusi, quando si aprono e dove porteranno allora
  function htmlAdesso(s, info) {
    var luna = function (l, chiaveLuna) {
      var dove = doveLuna(l.posizione);
      if (!l.inCielo) {
        var sorge = fraOre(s, chiaveLuna);
        if (sorge) dove = 'sorge alle ' + sorge.ora;
      }
      return '<figure class="lune-luna" data-luna="' + chiaveLuna + '"' + (chiaveLuna === s.prevale && s.aperti ? ' data-prevale' : '') + '>' +
        '<span class="lune-notte">' + disco(l.tessera, l.nome + ', ' + l.nomeFase) + '</span>' +
        '<figcaption><span class="lune-nome">' + l.nome + '</span><span class="lune-fase">' + l.nomeFase + '</span>' +
        '<span class="lune-dove' + (l.inCielo ? '' : ' spento') + '">' + dove + '</span></figcaption></figure>';
    };
    var cielo = '<div class="lune-cielo" role="group" aria-label="Le lune ' + (info.scelta ? 'all’ora scelta' : 'adesso') + '">' +
      luna(s.trammel, 'trammel') + luna(s.felucca, 'felucca') + '</div>';

    var cambio = s.tutteConVoi ? null : prossimoCambio(s), testa;
    var alle = function (c) { return c.ora + (c.giorno.giorno !== s.giorno ? ' ' + di('del', c.giorno) + breve(c.giorno) : ''); };
    // prossimoCambio guarda 72 ore avanti: a meta' mese le due lune si danno il cambio in cielo per piu' giorni
    if (s.tutteConVoi) testa = 'Le pietre lunari sono <strong>tutte con voi</strong>: nessun portale lunare si apre finché non ne posate una.';
    else if (s.aperti) testa = 'Portali lunari <strong>aperti</strong>' + (cambio ? ' fino alle ' + alle(cambio) : ' per più di tre giorni') + '.';
    else testa = 'Portali lunari <strong>chiusi</strong>: nessuna luna in cielo' + (cambio ? '. Si aprono alle ' + alle(cambio) : '') + '.';
    // i portali si aprono all'ora intera: allora vale la prima mezz'ora (e, a pari distanza, anche la seconda)
    var poi = s.tutteConVoi ? null : s.aperti ? s : cambio ? stato(cambio.giorno, cambio.ora + ':00', s.pietre) : null;
    var frase = poi ? frasePortale(poi, !s.aperti) : '';
    return cielo +
      '<div class="lune-portale">' +
      '<p class="lune-portale-testa">' + tessera(605, 0.5) + '<span>' + testa + '</span></p>' +
      (frase ? '<p class="lune-portale-meta">' + frase + '</p>' : '') +
      (info.avvisi || []).map(function (a) { return '<p class="lune-avviso">' + a + '</p>'; }).join('') +
      '</div>';
  }

  // le otto pietre: il disegno della pietra (la sua fase) e, dallo spoiler «Prudente», la runa della virtu' del suo
  // santuario; dove sta (con voi, posata altrove) e, se i portali sono aperti, la meta di adesso (riga blu 09). altro:
  // un capoverso in piu' sotto la regola, testo semplice (il modo combattimento)
  function htmlPietre(s, pietre, altro) {
    var liv = livello();
    var voci = PIETRE_INIZIALI.map(function (iniziale, i) {
      var q = pietre ? pietre[i] : iniziale, st = pietre ? (portata(q) ? 'portata' : spostata(q, i) ? 'spostata' : 'a-posto') : 'a-posto';
      // la meta: la pietra a cui porta il portale, se si arriva li' (una pietra con voi non e' una meta)
      var meta = liv > 0 && s.aperti && s.pietra === i && !!s.dove, fase = i === 0 ? 0 : 8 - i;
      var dove = st === 'portata' ? 'con voi: lì non si apre un portale' : st === 'spostata' ? 'posata lontano dal santuario' :
        (liv > 0 ? 'al ' + SANTUARI[i] : 'al suo santuario');
      var nome = 'la pietra ' + (liv === 0 ? CON_FASI[fase] : DELLA[i]);
      var etichetta = nome + ', ' + dove + (meta ? ': il portale porta qui adesso' : '');
      var clic = liv > 0 && st !== 'portata';
      var dentro = '<span class="lune-pietra-disegno">' + disco(TESSERA_LUNA + i) + '</span>' +
        (liv > 0 ? '<span class="lune-pietra-runa">' + tessera(TESSERA_RUNA + i, 1) + '</span>' : '') +
        '<span class="nascosto">' + esc(etichetta) + '</span>';
      var titolo = esc(maiuscola(etichetta));
      // il nome del punto sulla carta: il santuario, o la pietra stessa se e' posata altrove
      var qui = st === 'spostata' ? 'Pietra lunare ' + DELLA[i] : SANTUARI[i];
      return '<li class="lune-pietra" data-stato="' + st + '"' + (meta ? ' data-meta' : '') + '>' +
        (clic ? '<button type="button" class="lune-mostra" title="' + titolo + ': mostrala sulla carta" data-x="' + q[0] + '" data-y="' + q[1] +
          '" data-z="' + q[2] + '" data-nome="' + esc(qui) + '">' + dentro + '</button>' :
          '<span class="lune-pietra-ferma" title="' + titolo + '">' + dentro + '</span>') + '</li>';
    }).join('');
    var regola = liv === 0 ?
      'Ogni pietra ha il disegno di una fase della luna, e il portale sceglie la meta dalla fase della luna più alta (Compendio, «Cosmologia»).' :
      'Ogni pietra ha il disegno di una fase: il portale porta alla pietra che somiglia alla luna più vicina allo zenit, anche con la luna nuova (la pietra dell’Onestà).';
    regola += ' È la regola del gioco originale (prova P8).';
    return '<h3 class="lune-titoletto">Le pietre lunari</h3><ol class="lune-pietre">' + voci + '</ol>' +
      '<p class="nota-grigia lune-regola">' + regola + '</p>' +
      (altro ? '<p class="nota-grigia lune-regola lune-combattimento">' + esc(altro) + '</p>' : '');
  }

  // il calendario: sette righe di 24 ore, un tratto per finestra del colore della meta (i colori delle virtu' di
  // Ultima IV, col contorno 00 perche' il giallo e il bianco si vedano sulla pergamena); sotto, l'elenco per meta, che
  // dice le stesse finestre a parole. Un'ora e' di 5 pixel di gioco (4 e uno di stacco): dove la meta cambia ai :30 il
  // tratto si ferma a 2 pixel dall'inizio dell'ora (una mezz'ora sola e' di 1 o 2 pixel: niente contorno ai lati)
  var PASSO = 5, ALTO = 7, RIGA = 9, SINISTRA = 18, SOPRA = 11;
  function xMezza(u) { return SINISTRA + Math.floor(u * PASSO / 2); }
  // minuto: quello dell'ora del gioco; dai :30 l'elenco parte dalla seconda mezz'ora (la prima e' passata)
  function htmlCalendario(inizio, pietre, minuto) {
    var liv = livello(), giorni = 7, righe = [], i;
    // da mezzanotte del giorno di partenza, per disegnare giorni interi; l'elenco parte dall'ora
    var tutte = mezzore(inizio, 0, giorni, pietre);
    for (i = 0; i < giorni; i++) righe.push(tutte.slice(i * 48, i * 48 + 48));
    var largo = SINISTRA + 24 * PASSO, alto = SOPRA + giorni * RIGA;
    // la meta di un tratto; un tratto in cui si resta dove si e' puo' unire ore con pietre diverse, tutte con voi
    var nomeMeta = function (st, tratto) {
      if (!st.dove) {
        var con = [];
        tratto.forEach(function (o) {
          var t = o.stato, n = t.pietra === null ? null : liv === 0 ? CON_FASI[t.fasePrevale] : DELLA[t.pietra];
          if (n !== null && con.indexOf(n) < 0) con.push(n);
        });
        if (!con.length) return 'il portale lascia dove si è';
        return (con.length === 1 ? 'la pietra ' + con[0] + ' è con voi' : 'le pietre ' + con.slice(0, -1).join(', ') + ' e ' +
          con[con.length - 1] + ' sono con voi') + ': il portale lascia dove si è';
      }
      if (liv === 0) return 'la pietra ' + CON_FASI[st.fasePrevale] + (st.spostata ? ', dove l’avete posata' : '');
      return st.spostata ? 'la pietra ' + DELLA[st.pietra] + ', dove l’avete posata' : SANTUARI[st.pietra];
    };
    var svg = '<svg class="lune-calendario" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ' + largo + ' ' + alto + '"' +
      ' style="width:calc(' + largo + ' * var(--px));height:calc(' + alto + ' * var(--px))" shape-rendering="crispEdges"' +
      ' role="img" aria-label="Calendario dei portali lunari ' + di('dal', inizio) + esc(lungo(inizio)) + ' per sette giorni: ' +
      'l’elenco qui sotto dice le stesse finestre a parole">' +
      '<defs><pattern id="lune-retino" width="2" height="2" patternUnits="userSpaceOnUse">' +
      '<rect class="lune-c-retino" width="1" height="1"/><rect class="lune-c-retino" x="1" y="1" width="1" height="1"/></pattern></defs>';
    [0, 6, 12, 18].forEach(function (h) {
      svg += '<text class="lune-c-scritta" x="' + (SINISTRA + h * PASSO) + '" y="7">' + h + '</text>';
    });
    righe.forEach(function (riga, r) {
      var y = SOPRA + r * RIGA, d = riga[0].data;
      svg += '<text class="lune-c-scritta' + (r === 0 ? ' lune-c-primo' : '') + '" x="0" y="' + (y + 7) + '">' + d.giorno + '</text>';
      svg += '<rect class="lune-c-fondo" x="' + SINISTRA + '" y="' + (y + 3) + '" width="' + (24 * PASSO - 1) + '" height="1"/>';
      var u = 0;
      while (u < 48) {
        var st = riga[u].stato;
        if (!st.aperti) { u++; continue; }
        var k = chiave(st), e = u + 1;
        while (e < 48 && riga[e].stato.aperti && chiave(riga[e].stato) === k) e++;
        var x = xMezza(u), w = xMezza(e) - x - 1, retino = st.dove ? '' : ' fill="url(#lune-retino)"';
        svg += '<g class="lune-c-tratto" data-pietra="' + (st.dove ? st.pietra : 'nessuna') + '">' +
          '<title>' + esc(lungo(d) + ', ' + oreMezze(u, e) + ': ' + nomeMeta(st, riga.slice(u, e))) + '</title>' +
          '<rect class="lune-c-orlo" x="' + x + '" y="' + y + '" width="' + w + '" height="' + ALTO + '"/>' +
          (w >= 3 ? '<rect class="lune-c-dentro" x="' + (x + 1) + '" y="' + (y + 1) + '" width="' + (w - 2) + '" height="' + (ALTO - 2) + '"' + retino + '/>' :
            '<rect class="lune-c-dentro" x="' + x + '" y="' + (y + 1) + '" width="' + w + '" height="' + (ALTO - 2) + '"' + retino + '/>') + '</g>';
        u = e;
      }
    });
    // l'ora di partenza: una freccia di pixel sopra la sua colonna
    var xa = SINISTRA + inizio.ora * PASSO;
    svg += '<path class="lune-c-adesso" d="M' + xa + ' ' + (SOPRA - 3) + 'h' + (PASSO - 1) + 'v1h-1v1h-' + (PASSO - 3) + 'v-1h-1z"/>';
    svg += '</svg>';

    // l'elenco per meta, dall'ora di partenza (dalla sua seconda mezz'ora, se e' gia' passata la prima)
    var dall = mezzore(inizio, inizio.ora, giorni, pietre);
    if (minuto >= 30) dall = dall.slice(1);
    var finestre = finestreDi(dall), perMeta = {};
    finestre.forEach(function (f) {
      var k = !f.dove ? 'nessuna' : (liv === 0 ? 'f' + f.fase : 'p' + f.pietra);
      (perMeta[k] = perMeta[k] || []).push(f);
    });
    // le chiavi: le otto pietre (con lo spoiler «Nessuno» le fasi che vi portano), poi «Resta dov'è» se una pietra di
    // meta e' con voi
    var chiavi = [];
    for (i = 0; i < 8; i++) chiavi.push((liv === 0 ? 'f' : 'p') + i);
    if (perMeta.nessuna) chiavi.push('nessuna');
    var voci = chiavi.map(function (k) {
      var lista = perMeta[k] || [], segno, nome, testo, n, pietra = null;
      if (k === 'nessuna') {
        // accanto al segno la tessera del portale lunare (605), come la runa o la fase delle altre voci
        segno = '<span class="lune-segno" data-pietra="nessuna" aria-hidden="true"></span>' + tessera(605, 1);
        nome = 'Resta dov’è';
      } else if (k.charAt(0) === 'f') {
        n = +k.slice(1);
        pietra = (8 - n) % 8;
        segno = '<span class="lune-segno" data-pietra="' + pietra + '" aria-hidden="true"></span>' + disco(tesseraFase(n));
        nome = maiuscola(NOMI_FASI[n]);
      } else {
        n = +k.slice(1);
        pietra = n;
        segno = '<span class="lune-segno" data-pietra="' + n + '" aria-hidden="true"></span>' + tessera(TESSERA_RUNA + n, 1);
        nome = VIRTU[n];
      }
      if (pietre && pietra !== null && portata(pietre[pietra])) testo = 'la pietra è con voi: lì non si arriva';
      else {
        if (pietre && pietra !== null && spostata(pietre[pietra], pietra)) nome += ' (posata altrove)';
        testo = lista.length ? lista.map(testoFinestra).join('; ') : 'nessuna finestra in questi giorni';
      }
      return '<li class="lune-finestra' + (lista.length ? '' : ' vuota') + '">' +
        '<span class="lune-finestra-segno">' + segno + '</span>' +
        '<span class="lune-finestra-testo"><span class="lune-finestra-nome">' + esc(nome) + '</span> ' +
        '<span class="lune-finestra-ore">' + esc(testo) + '</span></span></li>';
    }).join('');
    return '<div class="lune-calendario-riquadro">' + svg + '</div><ul class="lune-finestre">' + voci + '</ul>';
  }

  // stato del pannello per ogni elemento: vivo, la data scelta nel pianificatore
  var pannelli = [];
  function registro(el) {
    for (var i = 0; i < pannelli.length; i++) if (pannelli[i].el === el) return pannelli[i];
    var r = { el: el, vivo: null, scelta: null, parti: null, cielo: '' };
    pannelli.push(r);
    return r;
  }

  function statoDi(vivo) {
    if (!vivo) return null;
    return vivo.stato && typeof vivo.stato === 'object' ? vivo.stato : (vivo.data ? vivo : null);
  }

  // le pietre dello stato del gioco: una tabella tutta a zero vuol dire «tutte con voi». La lettura non ancora valida
  // (tutta a zero e nessuna pietra lunare nell'inventario, la regola del cronista) la toglie gia' api.php, azione vivo;
  // qui, per sicurezza, la tabella a zero vale solo in uno stato completo, con la data e la compagnia
  function pietreDi(st, noto) {
    if (!st || !noto) return null;
    var pv = pietreValide(st.pietre);
    if (tutteConVoi(pv) && !(Array.isArray(st.compagnia) && st.compagnia.length)) return null;
    return pv;
  }

  // lo scheletro: le parti che cambiano si riscrivono solo se cambiano (il rotolo aria-live non rilegge tutto ogni
  // 20 secondi, e il pianificatore non perde il fuoco ne' il cursore mentre si scrive)
  function scheletro(r) {
    var el = r.el;
    el.innerHTML = '<div class="astro lune">' +
      '<p class="lune-quando-e"></p>' +
      '<div class="lune-striscia-riquadro"><canvas class="lune-striscia" width="144" height="20" aria-hidden="true"></canvas></div>' +
      '<div class="lune-adesso" aria-live="polite"></div>' +
      '<div class="lune-pietre-riquadro"></div>' +
      '<h3 class="lune-titoletto">I prossimi sette giorni</h3>' +
      '<form class="lune-pianifica" aria-label="Pianificatore: il giorno del mese e l’ora da cui guardare">' +
      '<label class="lune-campo">Giorno <input type="number" name="giorno" min="1" max="28" step="1" inputmode="numeric"></label>' +
      '<label class="lune-campo">Ora <input type="number" name="ora" min="0" max="23" step="1" inputmode="numeric"></label>' +
      '<button type="button" class="lune-ora-gioco" hidden></button>' +
      '</form>' +
      '<div class="lune-calendario-tutto"></div>' +
      '<p class="nota-grigia lune-spoiler"><span></span> <button type="button" class="come-link" data-apri-preferenze>Cambialo nelle Preferenze</button></p>' +
      '</div>';
    r.parti = {
      radice: el.querySelector('.lune'), quando: el.querySelector('.lune-quando-e'), striscia: el.querySelector('.lune-striscia'),
      adesso: el.querySelector('.lune-adesso'), pietre: el.querySelector('.lune-pietre-riquadro'),
      modulo: el.querySelector('.lune-pianifica'), oraGioco: el.querySelector('.lune-ora-gioco'),
      calendario: el.querySelector('.lune-calendario-tutto'), spoiler: el.querySelector('.lune-spoiler span')
    };
    r.cielo = '';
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

  function metti(nodo, html) { if (nodo.__html !== html) { nodo.innerHTML = html; nodo.__html = html; } }

  function disegna(r) {
    if (!r.parti || !r.el.contains(r.parti.radice)) scheletro(r);
    var p = r.parti, st = statoDi(r.vivo), liv = livello();
    var d = st ? leggiData(st.data) : null, h = st ? leggiOra(st.ora) : NaN;
    var noto = !!(d && d.giorno >= 1 && d.giorno <= 28 && h >= 0 && h <= 23);
    var base = noto ? { mese: d.mese, giorno: d.giorno, anno: d.anno, ora: h } : INIZIO;
    var inizio = r.scelta ? { mese: base.mese, giorno: r.scelta.giorno, anno: base.anno, ora: r.scelta.ora } : base;
    var pietre = pietreDi(st, noto);
    // l'ora del gioco coi minuti (in un'ora a pari distanza la meta cambia ai :30); l'ora scelta e' intera
    var s = stato(inizio, r.scelta || !noto ? inizio.ora : st.ora, pietre);
    var avvisi = [];
    if (!r.scelta && st) {
      if (+st.solitario === 1) avvisi.push('Siete in modalità solitaria: nei portali si entra solo con la compagnia riunita.');
      if (+st.veicolo) avvisi.push('Da un veicolo non si entra nei portali.');
      if (+st.combattimento === 1) avvisi.push(avvisoCombattimento(st));
      if (+st.z >= 1 && +st.z <= 4) avvisi.push('Sottoterra le lune non si vedono, ma i portali seguono lo stesso le fasi.');
    }
    var oraTesto = r.scelta || !noto ? String(inizio.ora) : String(st.ora).replace(/^0(\d)/, '$1');
    var nota = r.scelta ? 'ora scelta' : !noto ? 'nessuno stato del gioco: la partita nuova' :
      (r.vivo && r.vivo.attivo === false ? 'ultimo stato noto' : '');
    p.radice.setAttribute('data-spoiler', liv);
    metti(p.quando, esc(lungo(s)) + ', ore ' + esc(oraTesto) + (nota ? ' <span class="spento">(' + esc(nota) + ')</span>' : ''));
    metti(p.adesso, htmlAdesso(s, { scelta: !!r.scelta, avvisi: avvisi }));
    metti(p.pietre, htmlPietre(s, pietre, fraseCombattimento(st)));
    metti(p.calendario, htmlCalendario(inizio, pietre, r.scelta || !noto ? null : s.minuto));
    metti(p.spoiler, liv === 0 ? 'Spoiler «Nessuno»: le mete sono dette per fase della luna, non per santuario.' :
      liv === 1 ? 'Spoiler «Prudente»: si vedono le mete dei portali lunari.' : 'Spoiler «Tutto».');
    // il pianificatore: i valori si riscrivono solo se il fuoco non e' li'
    var f = p.modulo;
    if (!f.contains(document.activeElement)) { f.giorno.value = inizio.giorno; f.ora.value = inizio.ora; }
    p.oraGioco.hidden = !r.scelta;
    p.oraGioco.textContent = noto ? 'Torna al gioco' : 'La partita nuova';
    // il cielo del gioco a quell'ora (cielo.js), dove c'e'
    var firma = s.giorno + '|' + s.ora;
    if (firma !== r.cielo && U6.cielo && U6.cielo.disegna) {
      r.cielo = firma;
      var c = p.striscia;
      U6.cielo.disegna(c, s.giorno, s.ora, 0, false).then(function () { c.hidden = false; }, function () { c.hidden = true; });
    } else if (!U6.cielo) p.striscia.hidden = true;
    misura(r.el);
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
    if (el.__u6lune) return;
    el.__u6lune = true;
    el.addEventListener('input', function (e) {
      var f = e.target.form;
      if (!f || !f.classList.contains('lune-pianifica')) return;
      var g = Math.floor(+f.giorno.value), o = Math.floor(+f.ora.value);
      if (f.giorno.value === '' || f.ora.value === '' || !(g >= 1 && g <= 28) || !(o >= 0 && o <= 23)) return;   // a meta'
      r.scelta = { giorno: g, ora: o };
      disegna(r);
    });
    el.addEventListener('submit', function (e) { e.preventDefault(); });
    el.addEventListener('click', function (e) {
      if (e.target.closest('.lune-ora-gioco')) {
        r.scelta = null;
        disegna(r);
        r.parti.modulo.giorno.focus();
        return;
      }
      var b = e.target.closest('.lune-mostra');
      if (b) {
        mostra({ x: +b.dataset.x, y: +b.dataset.y, z: +b.dataset.z, nome: b.dataset.nome, da: 'lune' });
      }
    });
  }

  var ascolto = false;
  function ascolta() {
    if (ascolto || typeof document === 'undefined') return;
    ascolto = true;
    var tutti = function (vivo) {
      pannelli = pannelli.filter(function (r) { return r.el.isConnected; });
      pannelli.forEach(function (r) {
        if (vivo) r.vivo = vivo;
        if (!r.el.closest('[hidden]')) disegna(r);
      });
    };
    document.addEventListener('u6:vivo', function (e) { tutti(e.detail); });
    document.addEventListener('u6:spoiler', function () { tutti(null); });
  }

  // Il pannello «Lune» dentro el; vivo e' la risposta di api.php?azione=vivo ({attivo, stato}) o lo stato stesso.
  // Richiamarlo con lo stesso el aggiorna il pannello (tiene l'ora scelta nel pianificatore); da solo si aggiorna
  // anche all'evento u6:vivo (cielo.js, ogni 20 s) finche' non e' nascosto, e al cambio del livello di spoiler.
  function pannello(el, vivo) {
    if (!el) return;
    var r = registro(el);
    if (vivo) r.vivo = vivo;
    agganciaEventi(r);
    ascolta();
    osserva(r);
    if (typeof U6.spoilerPronto === 'function') U6.spoilerPronto().then(function () { disegna(r); });
    else disegna(r);
  }

  U6.Lune = { stato: stato, calendario: calendario, pannello: pannello, fasi: fasi, tesseraFase: tesseraFase,
    NOMI_FASI: NOMI_FASI, VIRTU: VIRTU, SANTUARI: SANTUARI, PIETRE_INIZIALI: PIETRE_INIZIALI };

  // il foglio del pannello, se la pagina non l'ha gia' messo (con la versione di questo script)
  if (typeof document !== 'undefined' && !document.querySelector('link[href*="css/pagine/astronomo.css"]')) {
    var sc = document.currentScript, v = sc && /[?&]v=([^&]+)/.exec(sc.src || ''), l = document.createElement('link');
    l.rel = 'stylesheet';
    l.href = 'assets/css/pagine/astronomo.css' + (v ? '?v=' + v[1] : '');
    document.head.appendChild(l);
  }
}());
