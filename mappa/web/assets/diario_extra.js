/* Diario, onda 2 dell'audit del 15/12/2026 (RAPPORTO.md, «Profondità» 1, 4, 5 e 6): il diario che ricorda.
   - In cima: la voce di taverna di oggi, i traguardi «quasi fatti» e le missioni ferme (api.php?azione=diario_extra,
     inc/api_diario.php; le voci le compone il cronista, mappa/diario_extra.py, una per giorno di gioco e livello).
   - La cronaca in capitoli: per sessione (di serie) o per giorno di Britannia, con un titolo scelto dalla riga piu'
     importante, il resoconto della sessione in testa (e' la riga piu' recente del capitolo), la strofa del bardo come
     epigrafe e, nei capitoli per giorno, la voce di taverna di quel giorno.
   - Le strade diverse: un passo chiuso da un'altra strada (passi.escluso, escluso_se del catalogo) si disegna barrato
     con il ricordo di cio' che e' successo (escluso_testo), non come un buco; «Cosa fare adesso» lo salta gia'.
   - In «Cosa fare adesso», per ogni missione aperta: da quanti giorni e' ferma e le parole mai chieste alla persona
     del passo dopo, quando il livello di spoiler (e l'indizio gia' mostrato) la lascia nominare.
   - Onda 4, la storia: in cima il pannello coi capitoli della trama che il cronista ha chiuso (mappa/storia.py): numero
     (l'ordine in cui si sono chiusi), titolo, epigrafe dal gioco, racconto delle strade prese. La storia fa da cornice, le
     sessioni stanno dentro: la cronaca si puo' dividere anche «per capitoli della storia», e dentro ogni capitolo della
     storia si leggono i capitoli di sessione.
   Tutto rispetta il livello di spoiler globale: con «Nessuno» niente persone ne' passi non visti; le parole delle voci
   le avete sentite voi. diario.js crea il modulo con U6.DiarioExtra(ctx) e lo chiama in pochi punti. */
(function () {
  'use strict';
  var U6 = window.U6, el = U6.el, esc = U6.esc;

  var FERMA = 2;               // giorni di gioco senza passi dopo i quali una missione e' «ferma» (come il cronista)
  var QUASI = 5, FERME = 4, PAROLE = 3;
  var RINFRESCO = 30000;       // ogni quanto si rilegge api.php?azione=diario_extra anche senza righe nuove
  var MODI = [['sessione', 'per sessione'], ['storia', 'per capitoli della storia'], ['giorno', 'per giorno di Britannia'],
    ['nessuno', 'senza capitoli']];
  var CHIUDE_CAPITOLO = /^Si chiude un capitolo:\s*/;    // storia.TESTO del cronista (riga 'capitolo', rif 'id/strade')
  // onda 3: le righe del cronista al «voi» («Riprendete il viaggio», «Cominciate il viaggio») e quelle di prima
  var APRE_SESSIONE = /^(Comincia(te)?|Riprend(i|ete)) il viaggio/;
  // quanto conta una riga per il titolo del capitolo (come PRIORITA_CANTO del cronista, per tipo di riga)
  var PESO = { finale: 100, capitolo: 95, quest: 80, gargoyle: 75, oggetto: 70, traguardo: 65, reazione: 60, livello: 58, luogo: 55,
    compagnia: 55, viaggio: 50, karma: 45, livello_personaggio: 40, morte: 35, incontro: 30, veicolo: 20, record: 10 };
  var GIA = '(già compiuto prima del diario)';
  var T_VOCE = 402, T_QUASI = 527, T_FERMA = 691;

  U6.DiarioExtra = function (ctx) {
    var dati = null, letti = { partita: null, ultimo: -1, quando: 0 }, inVolo = false;
    var modo = U6.leggi('diario.capitoli', 'sessione');
    if (!MODI.some(function (m) { return m[0] === modo; })) modo = 'sessione';

    // --- dati ----------------------------------------------------------------------------------------------------
    function voceDi(giorno, livello) {
      var v = (dati && dati.voci || []).filter(function (x) { return x && x.giorno === giorno; })[0];
      var x = v && Array.isArray(v.voci) ? v.voci[livello] : null;
      return x && typeof x.testo === 'string' && x.testo ? x : null;
    }
    function nome(n) { var p = ctx.persone()[n]; return p && typeof p.nome === 'string' && p.nome ? p.nome : null; }
    function giorniDa(gioco, data) {
      var a = minuti(gioco), b = minuti(data + ' 00:00');
      return a === null || b === null ? null : Math.max(0, Math.floor(b / 1440) - Math.floor(a / 1440));
    }
    function minuti(g) {
      var m = /^(\d{1,2})-(\d{1,2})-(\d{1,4})(?: (\d{1,2}):(\d{2}))?/.exec(String(g || ''));
      if (!m) return null;
      return ((((+m[3]) * 12 + (+m[1] - 1)) * 28 + (+m[2] - 1)) * 24 + (+(m[4] || 0))) * 60 + (+(m[5] || 0));
    }
    function giornoDi(gioco) { var m = /^(\d{1,2}-\d{1,2}-\d{1,4})\b/.exec(String(gioco || '')); return m ? m[1] : null; }

    function carica(forza) {
      var partita = ctx.partita(), ultimo = ctx.ultimoId();
      if (!partita || inVolo) return;
      if (!forza && letti.partita === partita && letti.ultimo === ultimo && Date.now() - letti.quando < RINFRESCO) return;
      inVolo = true;
      U6.api('diario_extra', null, { partita: partita }).then(function (r) {
        if (!r || r.errore || r.partita !== ctx.partita()) return;
        var prima = JSON.stringify(dati && [dati.voci, dati.oggi]), storiaPrima = JSON.stringify(dati && dati.storia);
        dati = r;
        letti = { partita: partita, ultimo: ultimo, quando: Date.now() };
        disegnaCima();
        ctx.ridisegnaAdesso();
        // le voci dei capitoli per giorno arrivano dopo la cronaca
        if (modo === 'giorno' && JSON.stringify([dati.voci, dati.oggi]) !== prima) ctx.disegnaCronaca();
        // e le epigrafi dei capitoli della storia
        if (modo === 'storia' && JSON.stringify(dati.storia) !== storiaPrima) ctx.disegnaCronaca();
      }).catch(function () { /* al prossimo giro */ }).then(function () { inVolo = false; });
    }

    // --- in cima: voce di taverna, quasi fatti, missioni ferme ----------------------------------------------------
    // come la griglia dei Traguardi (e «Quasi fatti» di traguardi.js): i segreti solo con «Tutto»
    function visibile(t, livello) {
      if (livello < 2 && t.segreto) return false;
      return Math.min(2, Math.max(0, Math.floor(+t.spoiler || 0))) <= livello;
    }

    function htmlVoce(v, conPoi) {
      return '<p class="testo-voce">' + esc(v.testo) + '</p>' + (conPoi && v.chiesta_poi ?
        '<p class="nota-grigia voce-chiesta">Poi gliel\'avete chiesto.</p>' : '');
    }

    // le missioni aperte con almeno un passo, dalla piu' ferma (i giorni dall'ultimo passo)
    function ferme() {
      var oggi = dati && dati.oggi, ultimi = dati && dati.ultimi || {};
      if (!oggi) return [];
      return ctx.missioniAperte().aperte.filter(function (v) { return v.fatti > 0 && ultimi[v.q.id]; }).map(function (v) {
        return { v: v, giorni: giorniDa(ultimi[v.q.id].gioco, oggi) };
      }).filter(function (x) { return x.giorni !== null && x.giorni >= FERMA; })
        .sort(function (a, b) { return b.giorni - a.giorni; });
    }

    // --- la storia (onda 4) -------------------------------------------------------------------------------------
    function romano(n) {
      var r = '';
      [[10, 'X'], [9, 'IX'], [5, 'V'], [4, 'IV'], [1, 'I']].forEach(function (x) { while (n >= x[0]) { r += x[1]; n -= x[0]; } });
      return r;
    }
    function htmlEpigrafe(c) {
      var e = c && c.epigrafe;
      return e && e.testo ? '<blockquote class="epigrafe">«' + esc(e.testo) + '»<cite>' + esc(e.chi) + '</cite></blockquote>' : '';
    }
    // di che cosa manca si dice quanto concede il livello di spoiler: con «Nessuno» che la storia continua, con
    // «Prudente» quanti capitoli, con «Tutto» i titoli e che cosa li chiude (che solo allora arrivano dal server)
    function htmlResto(s, livello) {
      if (!s.continua) return '<p class="resto-storia">La storia è tutta scritta.</p>';
      if (livello === 2 && s.aperti.length) {
        return '<div class="resto-storia"><h3 class="titolo-resto">Ancora da scrivere</h3><ul class="capitoli-aperti">' + s.aperti.map(function (c) {
          return '<li><strong>' + esc(c.titolo) + '.</strong> ' + esc(c.da_fare) + '</li>';
        }).join('') + '</ul></div>';
      }
      if (livello === 0 || s.restano === null) {
        return '<p class="resto-storia">' + (s.chiusi.length ? 'Il resto è ancora da scrivere.' : 'La storia è ancora tutta da scrivere.') + '</p>';
      }
      return '<p class="resto-storia">' + (s.restano === 1 ? 'Un capitolo è ancora da scrivere.' :
        (s.chiusi.length ? 'Altri ' + s.restano : 'I suoi ' + s.restano) + ' capitoli sono ancora da scrivere.') + '</p>';
    }
    var storiaScritta = null, rilettureSpoiler = 0;
    function disegnaStoria() {
      var box = el('la-storia'), s = dati && dati.partita ? dati.storia : null, livello = ctx.livello();
      if (!box) return;
      box.hidden = !s;
      if (!s) { storiaScritta = null; return; }
      // il livello e' appena cambiato e la risposta e' ancora quella di prima: si rilegge (il server puo' non averlo gia'
      // salvato: al piu' tre volte, poi al prossimo giro)
      if (s.spoiler === livello) rilettureSpoiler = 0;
      else if (rilettureSpoiler < 3) { rilettureSpoiler++; setTimeout(function () { carica(true); }, 700); }
      var chiave = JSON.stringify([dati.partita, s, livello]);
      if (chiave === storiaScritta) return;
      // al ridisegno restano aperti quelli che erano aperti; al primo, l'ultimo capitolo chiuso
      var aperti = {}, prima = storiaScritta !== null, c = el('capitoli-storia');
      c.querySelectorAll('details[open]').forEach(function (d) { aperti[d.id] = true; });
      var noti = {};
      c.querySelectorAll('details').forEach(function (d) { noti[d.id] = true; });
      storiaScritta = chiave;
      var ultimo = s.chiusi.length - 1;
      c.innerHTML = (s.chiusi.length ? '<ol class="elenco-storia">' + s.chiusi.map(function (x, i) {
        var id = 'storia-' + x.id, apri = aperti[id] || (i === ultimo && (!prima || !noti[id]));
        var quando = x.gioco ? 'Chiuso il ' + U6.dataGioco(String(x.gioco).split(' ')[0]) + (x.reale ? ' · giocato il ' + U6.dataReale(x.reale).split(',')[0] : '') :
          'Chiuso prima che il diario lo raccontasse';
        return '<li><details class="capitolo-storia" id="' + esc(id) + '"' + (apri ? ' open' : '') + '><summary data-chiave="' + esc(id) + '">' +
          '<span class="numero-storia">' + romano(i + 1) + '</span><h3 class="titolo-storia">' + esc(x.titolo) + '</h3></summary>' +
          '<div class="corpo-storia">' + htmlEpigrafe(x) + '<p class="racconto-storia">' + esc(x.racconto) + '</p>' +
          '<p class="nota-grigia date-storia">' + esc(quando) + (x.traguardo ? ' · traguardo <a href="traguardi.php#t=' +
            encodeURIComponent(x.traguardo.id) + '">' + esc(x.traguardo.titolo) + '</a>' : '') + '</p></div></details></li>';
      }).join('') + '</ol>' : '') + htmlResto(s, livello);
      if (!prima) vaiAlCapitolo();
    }
    // «#storia-le_otto_rune» (dalla riga della cronaca, o da un indirizzo salvato) apre quel capitolo
    function vaiAlCapitolo() {
      var m = /^#(storia-[a-z0-9_]+)$/.exec(location.hash), d = m && el(m[1]);
      if (!d) return;
      d.open = true;
      d.scrollIntoView({ block: 'start' });
      d.querySelector('summary').focus({ preventScroll: true });
    }
    window.addEventListener('hashchange', vaiAlCapitolo);
    document.addEventListener('click', function (e) {          // lo stesso capitolo una seconda volta: l'ancora non cambia
      var a = e.target.closest && e.target.closest('a[href^="#storia-"]');
      if (a && a.getAttribute('href') === location.hash) { e.preventDefault(); vaiAlCapitolo(); }
    });

    function disegnaCima() {
      disegnaStoria();
      var box = el('in-cima');
      if (!box) return;
      if (!dati || !dati.partita) { box.hidden = true; return; }
      var livello = ctx.livello(), oggi = dati.oggi;
      // la voce di oggi; se oggi nessuno ne ha parlato, l'ultima, col suo giorno (codice-onda2.md 17: prima portava la
      // data di oggi)
      var voce = oggi ? voceDi(oggi, livello) : null, giornoVoce = voce ? oggi : null;
      if (!voce && dati.voci && dati.voci.length) {
        var ultima = dati.voci[dati.voci.length - 1];
        voce = ultima.voci && ultima.voci[livello];
        giornoVoce = voce ? ultima.giorno : null;
      }
      var quasi = (dati.quasi || []).filter(function (t) { return visibile(t, livello); }).slice(0, QUASI);
      var fermi = ferme().slice(0, FERME);
      box.hidden = !voce && !quasi.length && !fermi.length;
      el('voce-taverna').innerHTML = voce ? htmlVoce(voce, true) + (giornoVoce ? '<p class="nota-grigia quando-voce">' +
        (giornoVoce === oggi ? 'Oggi, ' : 'In Britannia il ') + esc(U6.dataGioco(giornoVoce)) + '</p>' : '') :
        '<p class="vuoto">Alla taverna, oggi, nessuno ha ancora parlato di voi.</p>';
      // onda 3 (sito.md difetto 8): il conto e la barra come nei Traguardi (U6.contoBarra), «5/6» e non «5 su 6» o «88%»
      var misure = quasi.map(function (t) { return U6.misuraConto(t.condizione, t.n, t.soglia); });
      el('quasi-fatti').innerHTML = quasi.length ? '<ol class="elenco-quasi" style="--cifre:' + U6.cifre(misure.map(function (m) { return m[0]; })) +
        '">' + quasi.map(function (t, i) {
        return '<li class="voce-quasi"><a class="titolo-quasi" href="traguardi.php#t=' + encodeURIComponent(t.id) + '">' + esc(t.titolo) +
          '</a>' + U6.contoBarra(t.n, t.soglia, 'Avanzamento: ' + t.titolo, misure[i]) +
          (t.carriera ? '<small class="nota-grigia"> per tutte le partite</small>' : '') + '</li>';
      }).join('') + '</ol>' : '<p class="vuoto">Nessun traguardo a metà strada, per ora.</p>';
      el('missioni-ferme').innerHTML = fermi.length ? '<ul class="elenco-ferme">' + fermi.map(function (x) {
        return '<li class="voce-ferma"><a class="titolo-ferma" href="#prossimo-' + esc(x.v.q.id) + '" data-quest="' + esc(x.v.q.id) + '">' +
          esc(x.v.q.titolo) + '</a> <span class="giorni-ferma">ferma da ' + x.giorni + ' giorni</span></li>';
      }).join('') + '</ul>' : '<p class="vuoto">Nessuna missione ferma: ogni filo si è mosso negli ultimi giorni.</p>';
    }

    // --- «Cosa fare adesso»: giorni e parole mai chieste di una missione aperta ------------------------------------
    // la persona del passo: con il grado 2 e 3 dell'indizio (il posto e la persona li mostra gia' htmlDove), con il
    // grado 1 solo se l'indizio vago la nomina, con il grado 0 («Nessuno») mai
    function personaConcessa(chiave, grado) {
      var x = ctx.indizi()[chiave], dove = x && x.dove, n = dove && typeof dove.png === 'number' ? dove.png : null;
      if (n === null || grado === 0 || !nome(n)) return null;
      if (grado >= 2) return n;
      var vago = x && Array.isArray(x.indizi) && typeof x.indizi[0] === 'string' ? x.indizi[0] : '';
      return new RegExp('(^|[^\\p{L}])' + nome(n).replace(/[.*+?^${}()|[\]\\]/g, '\\$&') + '($|[^\\p{L}])', 'u').test(vago) ? n : null;
    }
    function noteProssimo(v, grado) {
      if (!dati) return '';
      var righe = [], ultimi = dati.ultimi || {};
      if (v.fatti && dati.oggi && ultimi[v.q.id]) {
        var g = giorniDa(ultimi[v.q.id].gioco, dati.oggi);
        if (g !== null && g >= FERMA) righe.push('<p class="nota-ferma">Ferma da ' + g + ' giorni di Britannia.</p>');
      }
      var n = personaConcessa(v.chiave, grado);
      if (n !== null) {
        var parole = ((dati.parole || {})[n] || []).slice(0, PAROLE);
        if (parole.length) {
          righe.push('<p class="nota-parole">A ' + esc(nome(n)) + ' non avete mai chiesto di ' +
            parole.map(function (w) { return '<q class="parola-mai">' + esc(w) + '</q>'; }).join(', ') + ', che pure ha nominato.</p>');
        } else if (grado === 3 && (dati.parlato || []).indexOf(n) < 0) {
          righe.push('<p class="nota-parole">Con ' + esc(nome(n)) + ' non avete ancora parlato.</p>');
        }
      }
      return righe.join('');
    }

    // --- missioni: i passi chiusi da un'altra strada --------------------------------------------------------------
    // la dicitura «Un'altra strada» si legge una volta sola: e' scritta accanto al ricordo (codice-onda2.md 18)
    var SEGNO_STRADA = '<span class="segno segno-strada" aria-hidden="true">↷</span>';
    function passoEscluso(q, p, f, livello) {
      var ricordo = typeof p.escluso_testo === 'string' && p.escluso_testo ? p.escluso_testo : '';
      var quando = f.reale ? ' <small class="quando">' + esc(U6.dataReale(f.reale)) + '</small>' : '';
      // con «Nessuno» il passo che non si e' fatto resta coperto: solo il ricordo di cio' che e' successo
      var testo = livello === 0 ? '' : '<s class="testo-passo-escluso">' + esc(p.testo) + '</s>';
      return '<li class="altra-strada">' + SEGNO_STRADA + '<span class="testo-passo">' + testo +
        '<span class="ricordo-strada">' + (testo ? ' ' : '') + '<span class="etichetta-strada">Un\'altra strada' +
        (ricordo ? ':' : '.') + '</span>' + (ricordo ? ' ' + esc(ricordo) : '') + '</span>' + quando + '</span></li>';
    }
    // la classe di una riga della cronaca: una riga 'quest' di un passo escluso e' «un'altra strada»
    var cacheEsclusi = { passi: null, chiavi: {} };
    function classeEvento(e) {
      if (e.tipo !== 'quest' || e.rif == null) return '';
      var passi = ctx.passi();
      if (cacheEsclusi.passi !== passi) {
        cacheEsclusi = { passi: passi, chiavi: {} };
        (passi || []).forEach(function (p) { if (p && +p.escluso) cacheEsclusi.chiavi[p.quest + '/' + p.passo] = true; });
      }
      return cacheEsclusi.chiavi[String(e.rif)] ? ' evento-altra-strada' : '';
    }
    function segnoEvento(e) {
      return classeEvento(e) ? ' <span class="etichetta-strada">un\'altra strada</span>' : '';
    }

    // --- capitoli ----------------------------------------------------------------------------------------------
    function testoTitolo(e) {
      var t = String(e.testo || '').replace(GIA, '').trim();
      if (e.tipo === 'traguardo') t = t.replace(/^Traguardo sbloccato:\s*/, '');
      else if (e.tipo === 'capitolo') t = t.replace(CHIUDE_CAPITOLO, '');
      else if (e.tipo === 'quest') t = t.split(': ')[0];
      t = t.replace(/[.\s]+$/, '');
      if (t.length > 72) t = t.slice(0, 72).replace(/\s+\S*$/, '') + '…';
      return U6.maiuscola(t);
    }
    // una riga 'quest' pesa di piu' se la missione e' principale e se e' l'ultima riga di una missione compiuta (la
    // riga che la chiude); un passo chiuso da un'altra strada pesa meno di un passo fatto
    var cacheMissioni = { catalogo: null, passi: null, per: {}, fatti: {} };
    function missioneDi(id) {
      var cat = ctx.catalogo(), passi = ctx.passi();
      if (cacheMissioni.catalogo !== cat || cacheMissioni.passi !== passi) {
        cacheMissioni = { catalogo: cat, passi: passi, per: {}, fatti: {} };
        (cat && cat.quest || []).forEach(function (q) { cacheMissioni.per[q.id] = q; });
        (passi || []).forEach(function (p) { cacheMissioni.fatti[p.quest + '/' + p.passo] = true; });
      }
      return cacheMissioni.per[id];
    }
    function peso(e, ultimaDi) {
      if (ctx.annullate()[e.id]) return 0;                     // un tratto annullato non da' il titolo a un capitolo
      if (String(e.testo || '').indexOf(GIA) >= 0) return 1;
      var p = PESO[e.tipo] || 0;
      if (e.tipo === 'quest' && e.rif != null) {
        var id = String(e.rif).split('/')[0], q = missioneDi(id);
        if (q && q.tipo === 'principale') p += 5;
        if (q && ultimaDi[id] === e.id && q.passi.every(function (x) { return cacheMissioni.fatti[id + '/' + x.id]; })) p += 10;
      }
      return classeEvento(e) ? p - 30 : p;
    }
    function strofa(e) {
      var t = String(e.testo), i = t.indexOf(': «');
      if (e.tipo !== 'canto' || i < 0 || t.slice(-1) !== '»') return null;
      return { chi: t.slice(0, i).replace(/^Al bivacco\s+/, '').replace(/\s+canta$/, ''), versi: t.slice(i + 3, -1).split(' / ') };
    }

    // i capitoli di tutta la cronaca (non solo delle righe visibili: numeri e titoli non cambiano coi filtri)
    // Onda 4: il modo 'storia' chiude un capitolo alla sua riga 'capitolo' (con le righe dello stesso istante che la
    // seguono: il suo traguardo); le righe dopo l'ultimo capitolo chiuso sono quello che si sta scrivendo. Un capitolo gia'
    // chiuso prima del diario, o annullato da un caricamento, non divide niente
    var caches = {};
    function capitoli(come) {
      var modo_ = come || modo, cacheCap = caches[modo_] || { chiave: null };
      var ev = ctx.eventi(), chiave = [modo_, ev.length, ev.length ? ev[ev.length - 1].id : 0, (ctx.passi() || []).length, Object.keys(ctx.annullate()).length].join(':');
      if (cacheCap.chiave === chiave) return cacheCap.capitoli;
      var lista = [], cur = null, visti = {}, quanti = 0;
      ev.forEach(function (e) {
        var nuovo;
        if (modo_ === 'storia') {
          var chiude = e.tipo === 'capitolo' && !ctx.annullate()[e.id] && String(e.testo).indexOf(GIA) < 0 ? String(e.rif).split('/')[0] : null;
          if (e.tipo === 'capitolo' && !ctx.annullate()[e.id] && !visti[String(e.rif).split('/')[0]]) { visti[String(e.rif).split('/')[0]] = true; quanti++; }
          else chiude = null;                                  // lo stesso capitolo due volte (due partite unite): la prima
          nuovo = !cur || (cur.chiuso && (chiude || !(e.tipo === 'traguardo' && e.gioco === cur.chiuso.gioco &&
            Math.abs(new Date(e.reale) - new Date(cur.chiuso.reale)) <= 2000)));
        } else if (modo_ === 'sessione') nuovo = !cur || (e.tipo === 'sessione' && APRE_SESSIONE.test(String(e.testo)) && cur.eventi.some(function (x) {
          return x.tipo !== 'partita';
        }));
        else { var g = giornoDi(e.gioco); nuovo = !cur || (g && g !== cur.giorno); }
        if (nuovo) { cur = { n: lista.length + 1, eventi: [], giorno: giornoDi(e.gioco) }; lista.push(cur); }
        if (!cur.giorno) cur.giorno = giornoDi(e.gioco);
        cur.eventi.push(e);
        if (chiude) { cur.chiuso = e; cur.storia = chiude; cur.numero = quanti; }
      });
      var per = {}, ultimaDi = {};
      ev.forEach(function (e) { if (e.tipo === 'quest' && e.rif != null) ultimaDi[String(e.rif).split('/')[0]] = e.id; });
      lista.forEach(function (c) {
        var migliore = null, mp = -1;
        c.eventi.forEach(function (e) {
          per[e.id] = c;
          var p = peso(e, ultimaDi);
          if (p > mp) { mp = p; migliore = e; }
          var s = strofa(e);
          if (s) c.strofa = s;
        });
        c.titolo = modo_ === 'storia' ? (c.chiuso ? testoTitolo(c.chiuso) : null) : mp > 0 && migliore ? testoTitolo(migliore) : null;
        var giorni = c.eventi.map(function (e) { return giornoDi(e.gioco); }).filter(Boolean);
        c.dal = giorni[0] || null;
        c.al = giorni[giorni.length - 1] || null;
        c.reale = c.eventi[0].reale;
      });
      caches[modo_] = { chiave: chiave, capitoli: { lista: lista, per: per } };
      return caches[modo_].capitoli;
    }

    function dateCapitolo(c) {
      var parti = [];
      if (c.dal) parti.push(c.dal === c.al || !c.al ? U6.dataGioco(c.dal) : 'dal ' + U6.dataGioco(c.dal) + ' al ' + U6.dataGioco(c.al));
      if (c.reale && modo === 'sessione') parti.push('giocato il ' + U6.dataReale(c.reale).split(',')[0]);
      return parti.join(' · ');
    }
    // la testa di un capitolo della storia: il numero e' quello del pannello, l'epigrafe la stessa
    function htmlTestaStoria(c) {
      var x = (dati && dati.storia && dati.storia.chiusi || []).filter(function (y) { return y.id === c.storia; })[0];
      var finita = !!(dati && dati.storia && !dati.storia.continua);       // tutti i capitoli chiusi: cio' che viene dopo
      return '<li class="capitolo capitolo-della-storia" id="capitolo-' + c.n + '"><header class="testa-capitolo">' +
        '<p class="numero-capitolo">' + (c.chiuso ? 'Capitolo ' + romano(c.numero) + ' della storia' : finita ? 'Dopo la storia' : 'La storia continua') + '</p>' +
        '<h3 class="titolo-capitolo">' + (c.chiuso ? '<a href="#storia-' + esc(c.storia) + '">' + esc(c.titolo) + '</a>' :
          finita ? 'Il viaggio continua' : 'Il capitolo che state scrivendo') + '</h3>' +
        '<p class="date-capitolo nota-grigia">' + esc(dateCapitolo(c)) + '</p>' + htmlEpigrafe(x) + '</header></li>';
    }
    function htmlTesta(c) {
      if (modo === 'storia') return htmlTestaStoria(c);
      var livello = ctx.livello(), voce = modo === 'giorno' && c.giorno ? voceDi(c.giorno, livello) : null;
      var titolo = c.titolo || (modo === 'giorno' && c.giorno ? U6.maiuscola(U6.dataGioco(c.giorno)) : 'Un capitolo senza imprese');
      return '<li class="capitolo" id="capitolo-' + c.n + '"><header class="testa-capitolo">' +
        '<p class="numero-capitolo">Capitolo ' + c.n + '</p>' +
        '<h3 class="titolo-capitolo">' + esc(titolo) + '</h3>' +
        '<p class="date-capitolo nota-grigia">' + esc(dateCapitolo(c)) + '</p>' +
        (c.strofa ? '<blockquote class="epigrafe">' + c.strofa.versi.map(esc).join('<br>') + '<cite>' + esc(c.strofa.chi) +
          ', al bivacco</cite></blockquote>' : '') +
        (voce ? '<div class="voce-capitolo"><span class="etichetta-voce">Voce di taverna</span>' + htmlVoce(voce, true) + '</div>' : '') +
        '</header></li>';
    }

    // le righe visibili (dalla piu' recente) divise nei loro capitoli, con la testa di ogni capitolo e, dentro, il
    // giorno reale quando cambia (come senza capitoli)
    // senza: il capitolo la cui testa c'e' gia' nella pagina (aggiungi, qui sotto)
    function htmlCapitoli(lista, rigaEvento, giornoReale, senza) {
      var cap = capitoli(), html = [], ultimo = senza || null, ultimoGiorno = '';
      var dentro = modo === 'storia' ? capitoli('sessione') : null, ultimaDentro = null;
      lista.forEach(function (e) {
        var c = cap.per[e.id];
        if (c && c !== ultimo) { html.push(htmlTesta(c)); ultimo = c; ultimoGiorno = ''; ultimaDentro = null; }
        // la storia e' la cornice: dentro, le sessioni coi loro titoli
        var d = dentro && dentro.per[e.id];
        if (d && d !== ultimaDentro) {
          html.push('<li class="sessione-dentro">Sessione ' + d.n + (d.titolo ? ': <span class="titolo-sessione">' + esc(d.titolo) + '</span>' : '') + '</li>');
          ultimaDentro = d;
          ultimoGiorno = '';
        }
        var g = giornoReale(e.reale);
        if (g !== ultimoGiorno) { html.push('<li class="giorno-reale">' + esc(g) + '</li>'); ultimoGiorno = g; }
        html.push(rigaEvento(e));
      });
      return html.join('');
    }

    // Onda 3 (codice-onda2.md 9): le righe nuove (dalla piu' recente) senza riscrivere la cronaca. Se la piu' vecchia
    // delle nuove sta nel capitolo in cima alla pagina, di quel capitolo si rifa' solo la testa (titolo, date, epigrafe
    // possono cambiare) e le righe nuove vanno sotto di lei, sopra quelle che c'erano (il separatore del giorno reale
    // che c'era si toglie se il giorno e' lo stesso: lo riscrivono le righe nuove); i capitoli nuovi vanno in cima.
    // false se non si puo' (la cima non e' un capitolo, o le righe nuove cadono in un capitolo piu' vecchio): allora la
    // pagina ridisegna tutto, come prima
    function aggiungi(box, nuovi, rigaEvento, giornoReale) {
      var cap = capitoli(), testa = box.firstElementChild;
      if (modo === 'storia') return false;        // un capitolo della storia ha dentro le sessioni: si ridisegna
      if (!nuovi.length || !testa || !testa.classList.contains('capitolo')) return false;
      var n = +String(testa.id).replace('capitolo-', ''), cv = cap.per[nuovi[nuovi.length - 1].id];
      if (!cv || cv.n < n) return false;
      var stessi = nuovi.filter(function (e) { return cap.per[e.id] && cap.per[e.id].n === n; });
      var dopo = nuovi.filter(function (e) { return !cap.per[e.id] || cap.per[e.id].n > n; });
      if (stessi.length) {
        var c = cap.per[stessi[0].id], primo = testa.nextElementSibling;
        if (primo && primo.classList.contains('giorno-reale') && primo.textContent === giornoReale(stessi[stessi.length - 1].reale)) primo.remove();
        testa.insertAdjacentHTML('afterend', htmlCapitoli(stessi, rigaEvento, giornoReale, c));
        testa.insertAdjacentHTML('beforebegin', htmlTesta(c));
        testa.remove();
      }
      if (dopo.length) box.insertAdjacentHTML('afterbegin', htmlCapitoli(dopo, rigaEvento, giornoReale));
      return true;
    }

    function disegnaScelta() {
      var box = el('scelta-capitoli');
      if (!box) return;
      box.innerHTML = '<span class="etichetta-capitoli">Capitoli:</span> ' + MODI.map(function (m) {
        return '<button type="button" class="come-link modo-capitoli" data-modo="' + m[0] + '" aria-pressed="' + (m[0] === modo) + '">' +
          esc(m[1]) + '</button>';
      }).join(' · ');
    }
    if (el('scelta-capitoli')) {
      el('scelta-capitoli').addEventListener('click', function (e) {
        var b = e.target.closest('button.modo-capitoli');
        if (!b || b.dataset.modo === modo) return;
        modo = b.dataset.modo;
        U6.scrivi('diario.capitoli', modo);
        disegnaScelta();
        var f = el('scelta-capitoli').querySelector('[data-modo="' + modo + '"]');
        if (f) f.focus();
        ctx.disegnaCronaca();
      });
      disegnaScelta();
    }
    // «Missioni ferme» porta alla sua missione in «Cosa fare adesso»
    if (el('missioni-ferme')) {
      el('missioni-ferme').addEventListener('click', function (e) {
        var a = e.target.closest('a[data-quest]'), meta = a && el('prossimo-' + a.dataset.quest);
        var t = meta && meta.querySelector('.titolo-cosa');
        if (!t) return;
        e.preventDefault();
        meta.scrollIntoView({ block: 'center' });
        t.focus({ preventScroll: true });
      });
    }

    return {
      carica: carica,
      ridisegna: function () { disegnaCima(); },
      conCapitoli: function () { return modo !== 'nessuno'; },
      htmlCapitoli: htmlCapitoli,
      aggiungi: aggiungi,
      noteProssimo: noteProssimo,
      passoEscluso: passoEscluso,
      classeEvento: classeEvento,
      segnoEvento: segnoEvento
    };
  };
}());
