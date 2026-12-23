/* Manuale: il Compendio (PROGETTO_F5.md 5.5). I documenti sono libri visti di dorso (manuale.php): il Compendio pagina
   per pagina, ogni pagina in un cartiglio con la scansione dell'originale nello smusso grigio; il manuale d'uso e il
   bestiario, una sezione per cartiglio; le domande del Compendio come la scheda del personaggio, una per chi le fa;
   la ScummVM italiana, cioe' come si avvia e che cosa aggiunge e corregge rispetto al gioco originale
   (dati/manuale.json, chiave "scummvm": il sorgente e' mappa/manuale/scummvm.json, che strumenti/genera_manuale.py
   copia). Ricerca, testo inglese a fronte, scansioni e documento scelto come prima.
   Un'ancora apre il suo documento prima di scorrere: manuale.php#bN la creatura N del Bestiario (le schede del
   bestiario personale degli Annali), #pN una pagina del Compendio, #uN il manuale d'uso, #q-... le domande, #m-... la
   ScummVM italiana, #nN la bottega del PNG N (#nc-... una citta', #n-giri i giri di denaro).
   F6.6 (PROGETTO_F6.md §3.8; D35 a, D38 a, D39 a): il sesto libro, «Botteghe», da dati/botteghe.json (lo scrive
   mappa/strumenti/genera_botteghe.py): per citta' un cartiglio per bottega con l'insegna, le ore al banco e «adesso»
   (U6.Botteghe e U6.Agenda di comune.js, all'ora della partita piu' recente), il listino come la
   tabella della scheda del personaggio e quanto si e' speso li' (il libro mastro: api.php?azione=conteggi,
   oro_speso per PNG). I filtri per insegna e per citta'; la ricerca e' «dove compro…»: le voci che la contengono, il
   prezzo piu' basso in cima, e chi la ricompra. Lo spoiler per bottega e per voce (U6.Botteghe.vista e .voci): con
   «Nessuno» solo le botteghe di chi si e' incontrato; i giri di denaro solo con «Tutto»; «Che cosa non c'è» e «Le prove
   nel gioco» col loro livello (testoA e provaVista: sotto, in breve e senza i nomi che il livello non fa). Chi
   viaggia (gli zingari, Mandrake) ha il suo giro, e il filtro per citta' lo trova in ogni citta' del giro. */
(function () {
  'use strict';
  var U6 = window.U6, el = U6.el, esc = U6.esc;
  var DOCUMENTI = ['compendio', 'uso', 'bestiario', 'quiz', 'scummvm', 'botteghe'];
  var INTESTAZIONI = {
    compendio: 'Il libro che accompagnava il gioco, tradotto pagina per pagina accanto alla scansione dell\'originale.',
    uso: 'Le istruzioni del gioco: il menu, lo schermo, i comandi e la magia, con le note sulla versione italiana.',
    bestiario: 'Le creature di Britannia come le descrive il Compendio, in ordine alfabetico.',
    botteghe: 'Chi vende e chi compra in Britannia: le merci, i prezzi e le ore al banco, dai dialoghi del gioco. I prezzi ' +
      'sono in monete d\'oro.'
  };
  // il segnaposto della ricerca: nelle botteghe si cerca un oggetto («dove compro le frecce?»)
  var SEGNAPOSTO = { botteghe: 'Cerca un oggetto o una bottega...' };
  // chi fa le domande del Compendio: il numero dell'attore (dati/personaggi.json) e' anche quello del ritratto
  // (assets/u6/ritratti/NNN.png, estrai_grafica.py)
  var INTERROGANTI = {
    'Lord British': { attore: 5, dove: 'All\'inizio del gioco' },
    'Mariah': { attore: 33, dove: 'Al Lycaeum' },
    'Selganor': { attore: 64, dove: 'A Minoc' }
  };
  // i reagenti (oggetti 65-72) e la loro tessera (BASETILE: 576-583), coi nomi di dati/incantesimi.json
  var REAGENTI = { 'perla nera': 576, 'muschio sanguigno': 577, 'aglio': 578, 'ginseng': 579, 'radice di mandragora': 580,
    'belladonna': 581, 'seta di ragno': 582, 'cenere sulfurea': 583 };
  var TELEFONO = '(max-width: 900px)';   // qui l'indice sta sopra il testo e scorre con la pagina (manuale.css)
  var dati = null, creature = [], documento = U6.leggi('manuale.doc', 'compendio');
  if (DOCUMENTI.indexOf(documento) < 0) documento = 'compendio';

  function telefono() { return !!(window.matchMedia && window.matchMedia(TELEFONO).matches); }

  function paragrafi(t) {
    return String(t || '').split(/\n\s*\n/).map(function (p) {
      return '<p>' + esc(p.trim()).replace(/\n/g, '<br>') + '</p>';
    }).join('');
  }

  // una sezione di testo; 'cornice' la mette in un cartiglio (manuale d'uso e bestiario: nel Compendio il cartiglio
  // e' la pagina). La capolettera la disegna il foglio, tranne dove la sezione continua dalla pagina prima.
  function sezione(s, idx, cornice) {
    var en = el('mostra-inglese').checked && s.testo_en;
    var segue = /segue\]\s*$/.test(s.titolo || '');
    return '<section class="sezione-manuale' + (cornice ? ' cartiglio' : '') + (en ? ' con-inglese' : '') + (segue ? ' segue' : '') +
      '" id="' + idx + '" aria-labelledby="' + idx + '-t">' +
      '<h2 id="' + idx + '-t">' + esc(s.titolo) + '</h2>' +
      (s.quiz ? '<p class="segno-quiz">' + U6.tesseraHtml(402, 0.5) + '<span>Qui c\'è la risposta a una domanda: ' + esc(s.quiz) + '</span></p>' : '') +
      '<div class="colonne-testo"><div lang="it" class="italiano">' + paragrafi(s.testo) + '</div>' +
      (en ? '<div lang="en" class="inglese"><h3>' + esc(s.titolo_en || '') + '</h3>' + paragrafi(s.testo_en) + '</div>' : '') +
      '</div>' + (s.nota ? '<p class="nota-grigia">Nota: ' + esc(s.nota) + '</p>' : '') + '</section>';
  }

  // il titolo del documento, con il Codex aperto del finale (END.SHP 2)
  function intestazione(titolo, testo) {
    return '<header class="testata-documento"><img class="codex" src="assets/u6/scene/end-02.png" width="57" height="41" alt="">' +
      '<div><h1>' + esc(titolo) + '</h1>' + (testo ? '<p class="nota-grigia">' + testo + '</p>' : '') + '</div></header>';
  }

  function trova(q, testi) {
    q = U6.normalizza(q);
    return !q || testi.some(function (t) { return U6.normalizza(t || '').indexOf(q) >= 0; });
  }

  // --- Compendio, manuale d'uso, bestiario ------------------------------------------------------------------
  function compendio(q, indice, html) {
    dati.compendio.pagine.forEach(function (p) {
      var sezioni = p.sezioni.filter(function (s) { return trova(q, [s.titolo, s.testo, s.titolo_en, s.testo_en]); });
      if (!sezioni.length) return;
      var id = 'p' + p.pagina, libretto = p.pagine_libretto ? 'libretto ' + esc(p.pagine_libretto) : '';
      indice.push('<li><a href="#' + id + '">Pagina ' + p.pagina + '</a>' + (libretto ? ' <small class="libretto">(' + libretto + ')</small>' : '') +
        '<ul>' + sezioni.map(function (s, i) { return '<li><a href="#' + id + '-' + i + '">' + esc(s.titolo) + '</a></li>'; }).join('') + '</ul></li>');
      html.push('<article class="pagina-compendio cartiglio" id="' + id + '" aria-label="Pagina ' + p.pagina + ' del Compendio">' +
        '<p class="folio"><span>Pagina ' + p.pagina + '</span>' + (libretto ? ' <span>· ' + libretto + '</span>' : '') + '</p>' +
        (el('mostra-scansione').checked ? '<figure class="scansione"><a class="smusso" href="' + p.immagine + '" target="_blank" rel="noopener" title="La scansione intera">' +
          '<img src="' + p.immagine + '" alt="Scansione della pagina ' + p.pagina + ' del Compendio" loading="lazy"></a>' +
          (p.illustrazioni ? '<figcaption>' + esc(p.illustrazioni) + '</figcaption>' : '') + '</figure>' : '') +
        '<div class="testo-pagina">' + sezioni.map(function (s, i) { return sezione(s, id + '-' + i, false); }).join('') + '</div></article>');
    });
  }

  function uso(q, indice, html) {
    dati.uso.sezioni.forEach(function (s, i) {
      if (!trova(q, [s.titolo, s.testo, s.titolo_en, s.testo_en])) return;
      indice.push('<li><a href="#u' + i + '">' + esc(s.titolo) + '</a></li>');
      html.push(sezione(s, 'u' + i, true));
    });
  }

  function bestiario(q, indice, html) {
    creature.forEach(function (c, i) {
      if (!trova(q, [c.nome, c.testo, c.nome_en, c.testo_en])) return;
      indice.push('<li><a href="#b' + i + '">' + esc(U6.maiuscola(c.nome)) + '</a></li>');
      html.push(sezione({ titolo: U6.maiuscola(c.nome), testo: c.testo, titolo_en: c.nome_en, testo_en: c.testo_en }, 'b' + i, true));
    });
  }

  // --- le domande del Compendio, come la scheda del personaggio: ritratto, nome e tabella ----------------------
  function quiz(q, indice, html) {
    var gruppi = {}, ordine = [];
    dati.quiz.forEach(function (d) {
      if (!trova(q, [d.domanda, d.domanda_en])) return;
      if (!gruppi[d.chi]) { gruppi[d.chi] = []; ordine.push(d.chi); }
      gruppi[d.chi].push(d);
    });
    html.push('<header class="testata-documento testata-quiz"><img class="codex" src="assets/u6/scene/end-02.png" width="57" height="41" alt="">' +
      '<div><h1>Le domande del Compendio</h1><p class="nota-grigia">All\'inizio del gioco Lord British, ' +
      'e più avanti Mariah al Lycaeum e Selganor a Minoc, controllano che abbiate letto il Compendio. Il gioco accetta la risposta ' +
      'se comincia con uno dei prefissi indicati (valgono anche le parole inglesi).</p>' +
      '<label class="interruttore nota-grigia"><input type="checkbox" id="rivela-risposte"> Mostra le risposte</label></div></header>');
    ordine.forEach(function (chi) {
      var info = INTERROGANTI[chi] || {}, id = 'q-' + U6.normalizza(chi).replace(/[^a-z0-9]+/g, '-');
      var n = String(info.attore || '').padStart(3, '0');
      indice.push('<li><a href="#' + id + '">' + esc(chi) + '</a> <small class="libretto">(' + gruppi[chi].length +
        (gruppi[chi].length === 1 ? ' domanda' : ' domande') + ')</small></li>');
      html.push('<section class="scheda-domande vellum" id="' + id + '" aria-labelledby="' + id + '-t">' +
        (info.attore ? '<img class="ritratto" src="assets/u6/ritratti/' + n + '.png" width="56" height="64" alt="Ritratto di ' + esc(chi) + '">' : '') +
        '<div class="domande"><h2 id="' + id + '-t">' + esc(chi) + '</h2>' +
        (info.dove ? '<p class="dove nota-grigia">' + esc(info.dove) + '</p>' : '') +
        '<table class="tabella-scheda tabella-quiz"><caption class="nascosto">Le domande di ' + esc(chi) + '</caption>' +
        '<thead><tr><th scope="col">Domanda</th><th scope="col">Risposta</th></tr></thead><tbody>' +
        gruppi[chi].map(function (d) {
          return '<tr><td class="domanda"><span lang="it">' + esc(d.domanda) + '</span><span class="domanda-en" lang="en">' + esc(d.domanda_en) + '</span></td>' +
            '<td class="risposta"><span class="nascosto coperta">Risposta nascosta</span><span class="prefissi">' +
            d.prefissi.map(function (p) { return '<code>' + esc(p) + '…</code>'; }).join(' ') + '</span></td></tr>';
        }).join('') + '</tbody></table></div></section>');
    });
    if (!ordine.length) html.push('<p class="vuoto">Nessuna domanda per questa ricerca.</p>');
  }

  // le risposte coperte dal retino; per i lettori di schermo le risposte coperte non ci sono
  function mostraRisposte(si) {
    var t = el('testo-manuale');
    t.classList.toggle('risposte-nascoste', !si);
    t.querySelectorAll('.risposta .prefissi').forEach(function (p) { if (si) p.removeAttribute('aria-hidden'); else p.setAttribute('aria-hidden', 'true'); });
    t.querySelectorAll('.risposta .coperta').forEach(function (c) { c.hidden = si; });
  }

  // --- la ScummVM italiana (dati/manuale.json, "scummvm", da mappa/manuale/scummvm.json) ----------------------
  function reagente(nome) {
    return '<span class="reagente">' + (REAGENTI[nome] ? U6.tesseraHtml(REAGENTI[nome], 0.5) : '') + esc(nome) + '</span>';
  }

  function ricette(r, dove) {
    if (!r.incantesimi) return '';
    return '<ul class="ricette">' + r.incantesimi.map(function (s) {
      return '<li><span class="incantesimo">' + esc(s.nome) + '</span> <i class="formula">' + esc(s.formula) + '</i><br>' +
        s[dove].map(reagente).join(' ') + '</li>';
    }).join('') + '</ul>';
  }

  // In testa «Come si avvia» (m.avvio: capoversi), che la ricerca lascia quando trova qualcosa li'; poi la tabella di cio'
  // che la ScummVM italiana aggiunge e corregge, riga per riga: come fa il gioco originale e come fa lei
  function scummvm(q, indice, html) {
    var m = dati.scummvm;
    if (!m) { html.push('<p class="vuoto">La tabella non c\'è ancora.</p>'); return; }
    var avvio = Array.isArray(m.avvio) && trova(q, m.avvio) ? m.avvio : [];
    var righe = m.righe.filter(function (r) {
      return trova(q, [r.voce, r.originale, r.scummvm].concat((r.incantesimi || []).map(function (s) {
        return [s.nome, s.formula].concat(s.originale, s.scummvm).join(' ');
      })));
    });
    html.push(intestazione(m.titolo, esc(m.introduzione)));
    if (!righe.length && !avvio.length) { html.push('<p class="vuoto">Nessun risultato per questa ricerca.</p>'); return; }
    if (avvio.length) {
      indice.push('<li><a href="#m-avvio">Come si avvia</a></li>');
      html.push('<section class="cartiglio foglio-scummvm" id="m-avvio" aria-labelledby="m-avvio-t"><h2 id="m-avvio-t">Come si avvia</h2>' +
        avvio.map(function (t) { return '<p>' + esc(t) + '</p>'; }).join('') + '</section>');
    }
    if (!righe.length) return;
    html.push('<div class="cartiglio foglio-scummvm"><table class="tabella-scheda tabella-scummvm"><caption class="nascosto">' + esc(m.titolo) + '</caption>' +
      '<thead><tr><th scope="col">Che cosa</th><th scope="col">Nel gioco originale</th><th scope="col">Nella ScummVM italiana</th></tr></thead><tbody>' +
      righe.map(function (r) {
        indice.push('<li><a href="#m-' + esc(r.id) + '">' + esc(r.voce) + '</a></li>');
        return '<tr id="m-' + esc(r.id) + '"><th scope="row">' + esc(r.voce) +
          (r.da_verificare ? ' <span class="bollo">da verificare</span>' : '') + '</th>' +
          '<td data-dove="Nel gioco originale">' + esc(r.originale) + ricette(r, 'originale') + '</td>' +
          '<td data-dove="Nella ScummVM italiana">' + esc(r.scummvm) + ricette(r, 'scummvm') + '</td></tr>';
      }).join('') + '</tbody></table></div>');
  }

  // --- le botteghe (F6.6) --------------------------------------------------------------------------------------
  // I dati arrivano la prima volta che servono (il libro scelto, o un'ancora #nN): dati/botteghe.json, le agende di
  // dati/personaggi.json, il foglio degli sprite (dati/sprite.json, per le insegne che icone.png non ha), lo spoiler e la
  // partita piu' recente (api.php?azione=personaggi: chi si e' incontrato, i passi, l'ultimo stato); poi, se
  // c'e' una partita, la spesa per PNG del libro mastro (api.php?azione=conteggi, oro_speso: gli scambi dei dialoghi)
  var B = U6.Botteghe, NOMI_SPOILER = ['Nessuno', 'Prudente', 'Tutto'];
  var bott = { dati: null, pers: {}, sprite: null, nomi: {}, luoghi: [], nascosti: [], ctx: B.contesto(null), speso: null, errore: null, promessa: null,
    insegna: String(U6.leggi('manuale.botteghe.insegna', '') || ''), citta: String(U6.leggi('manuale.botteghe.citta', '') || '') };
  function livelloSpoiler() { var v = +U6.spoiler(); return v === 0 || v === 2 ? v : 1; }
  function caricaBotteghe() {
    if (!bott.promessa) {
      bott.promessa = Promise.all([U6.dati('botteghe'), U6.dati('personaggi'), U6.dati('sprite').catch(function () { return null; }),
        U6.api('personaggi').catch(function () { return null; }), U6.spoilerPronto(),
        U6.dati('nomi_oggetti').catch(function () { return {}; }), U6.dati('luoghi').catch(function () { return []; })]).then(function (r) {
        bott.nomi = r[5] || {};
        bott.luoghi = Array.isArray(r[6]) ? r[6] : [];
        bott.dati = r[0] && Array.isArray(r[0].botteghe) ? r[0] : { botteghe: [], insegne: {}, giri: [] };
        bott.pers = {};
        (Array.isArray(r[1]) ? r[1] : []).forEach(function (p) { bott.pers[p.id] = p; });
        if (r[2] && r[2].foglio) bott.sprite = { tessera: r[2].tessera || {}, foglio: r[2].foglio, lato: +r[2].lato || 16, largo: (+r[2].colonne || 16) * (+r[2].lato || 16) };
        bott.ctx = B.contesto(r[3] && !r[3].errore && Array.isArray(r[3].partite) ? r[3] : null);
        if (!bott.ctx.partita) return null;
        return U6.api('conteggi', null, { partita: bott.ctx.partita, metriche: 'oro_speso' }).then(function (c) {
          if (!c || c.errore || !c.tabella) return;
          bott.speso = {};
          (c.metriche && c.metriche.oro_speso || []).forEach(function (x) {
            if (/^\d+$/.test(String(x.k1))) bott.speso[x.k1] = (bott.speso[x.k1] || 0) + (+x.somma || 0);
          });
        }, function () { /* niente libro mastro */ });
      }).catch(function (e) { bott.errore = e && e.message || String(e); });
    }
    return bott.promessa;
  }
  function trovaPng(n) { return bott.pers[n]; }
  // i testi in cui si cerca una voce: la voce, la merce e cio' che si porta, anche al plurale (dati/nomi_oggetti.json:
  // «frecce» trova la freccia)
  function testiVoce(v) {
    var t = [B.cosa(v), v.nome, v.menu, v.nome_porta];
    [v.obj].concat((v.porta || []).map(function (x) { return x && x.obj; })).forEach(function (o) {
      var n = o !== undefined && o !== null ? bott.nomi[o] : null;
      if (Array.isArray(n)) t.push(n[0], n[1]);
    });
    return t;
  }
  // la ricerca nelle botteghe: ogni parola della ricerca, senza l'ultima vocale se e' lunga (cosi' «frecce» trova la
  // freccia, anche in un testo rimasto col vecchio plurale «freccie», e «spade» la spada), in uno dei testi
  function cercaBottega(q, testi) {
    var parole = U6.normalizza(q).split(/[^a-z0-9']+/).filter(Boolean).map(function (w) { return w.length >= 5 ? w.replace(/[aeio]$/, '') : w; });
    var t = U6.normalizza(testi.filter(Boolean).join(' \u0001 '));
    return !parole.length || parole.every(function (w) { return t.indexOf(w) >= 0; });
  }
  function momento() { return U6.Agenda.quando(bott.ctx.stato); }
  function idCitta(c) { return 'nc-' + U6.normalizza(c).replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, ''); }
  function oraTesto(h) { return (h === 1 ? 'l\'una' : h === 0 ? 'mezzanotte' : h === 12 ? 'mezzogiorno' : 'le ' + h); }
  // le botteghe con quello che se ne vede, nei filtri: [{ b, vista, voci, nascoste, giro, citta, filtro }] (le nascoste
  // non ci sono). giro: dove sta il banco nella settimana (U6.Botteghe.giro); citta: le
  // citta' del giro per chi viaggia, se no quella della bottega; filtro: le citta' in cui la trovano il filtro e la
  // ricerca, cioe' quella della bottega (sotto cui sta nel libro) e quelle del giro
  function botteghePerSpoiler(l) {
    return bott.dati.botteghe.map(function (b) {
      var vista = B.vista(b, l, bott.ctx.noto, bott.ctx.fatto), x = { b: b, vista: vista, voci: [], nascoste: 0 };
      if (vista === 'piena') { var v = B.voci(b, l, bott.ctx.fatto); x.voci = v.voci; x.nascoste = v.nascoste; }
      x.giro = vista === 'nascosta' ? [] : B.giro(b, trovaPng(b.png), trovaPng, bott.luoghi);
      x.citta = B.citta(b, x.giro);
      x.filtro = x.citta.indexOf(String(b.citta)) >= 0 ? x.citta : [String(b.citta)].concat(x.citta);
      return x;
    }).filter(function (x) { return x.vista !== 'nascosta'; });
  }
  // il giro a parole per chi viaggia: «a Yew da mezzogiorno del 2º giorno della settimana, a Trinsic …»; '' per chi non
  // viaggia
  function testoGiro(x) { return B.viaggia(x.giro) ? B.testoGiro(x.giro) : ''; }
  function unisci(parti) { return parti.length > 1 ? parti.slice(0, -1).join(', ') + ' e ' + parti[parti.length - 1] : parti[0] || ''; }
  // --- lo spoiler dei testi in fondo al libro e delle insegne, che non sono di una bottega ---
  // I nomi che col livello l non si fanno:
  // - con «Nessuno» chi non si e' incontrato, come nella pagina Personaggi («chi non si e' incontrato non si nomina»):
  //   i bottegai e gli altri personaggi di dati/personaggi.json col nome proprio, per esempio Loubet negli addestratori
  //   (non quelli senza maiuscole, come «ed», ne' col nome uguale al tipo, ne' quelli di NOMI_COMUNI);
  // - con «Prudente» quelli delle botteghe nascoste (Wanda);
  // - con «Tutto» nessuno.
  // NOMI_COMUNI: i nomi di dati/personaggi.json che sono parole qualsiasi (i titoli dei gargoyle, i ciclopi «Papà» e
  // «Mamma»): in un testo scritto a mano non sono il nome di nessuno, e una frase che comincia con «Guaritore» resta
  var NOMI_COMUNI = ['Custode', 'Fabbricante di lenti', 'Incantatore di serpenti', 'Artigiano', 'Guaritore', 'Armaiolo',
    'Cuoco', 'Papà', 'Mamma'];
  function nomiNascosti(l) {
    if (l >= 2) return [];
    var nomi = bott.dati.botteghe.filter(function (b) { return B.vista(b, l, bott.ctx.noto, bott.ctx.fatto) !== 'piena'; })
      .map(function (b) { return String(b.nome || ''); });
    if (l === 0) {
      Object.keys(bott.pers).forEach(function (n) {
        var p = bott.pers[n], nome = p && typeof p.nome === 'string' ? p.nome : '';
        if (nome.length < 3 || !/[A-ZÀ-Ý]/.test(nome) || NOMI_COMUNI.indexOf(nome) >= 0 ||
          nome.toLowerCase() === String(p.tipo || '').toLowerCase() || bott.ctx.noto(+n)) return;
        nomi.push(nome);
      });
    }
    return nomi.filter(function (n, i) { return n && nomi.indexOf(n) === i; });
  }
  function reNomi(nomi) {
    return nomi.length ? new RegExp('(^|[^\\wÀ-ÿ\'])(' + nomi.map(function (n) { return n.replace(/[.*+?^${}()|[\]\\]/g, '\\$&'); }).join('|') + ')(?![\\wÀ-ÿ])') : null;
  }
  // Il testo t senza i nomi che il livello non fa (nomi, da nomiNascosti), in tre passi:
  // 1. una parentesi che ne fa uno sparisce: «ricompra a metà prezzo (Gherick a un terzo)» diventa «ricompra a metà
  //    prezzo», «Cinque guaritori su sette (Tiberius, Tara, …) curano» diventa «Cinque guaritori su sette curano»;
  // 2. in ogni frase, una proposizione (fra due «;») che ne fa uno sparisce: «…, se il karma è almeno 40; Dargoth e
  //    Dezana no: «Per guarirvi devo essere pagato.»» diventa «…, se il karma è almeno 40.»;
  // 3. una proposizione col nome dopo i suoi due punti resta fino ai due punti: «Nessuno insegna per denaro: forza,
  //    destrezza… le danno solo gli altari delle virtù e Loubet, gratis.» diventa «Nessuno insegna per denaro.».
  // Se non resta niente, '' (il testo non si vede).
  function senzaNomi(t, nomi) {
    var re = reNomi(nomi);
    t = String(t || '');
    if (!re || !re.test(t)) return t;
    t = t.replace(/\s*\([^()]*\)/g, function (x) { return re.test(x) ? '' : x; });
    if (!re.test(t)) return t;
    return t.split(/(?<=[.!?]»?)\s+(?=[A-ZÀ-Ý«])/).map(function (f) {
      var parti = f.split(/;\s+/).map(function (c) {
        if (!re.test(c)) return c;
        var k = c.indexOf(': ');
        return k > 0 && !re.test(c.slice(0, k)) ? c.slice(0, k) : null;
      }).filter(Boolean);
      if (!parti.length) return '';
      var s = parti.join('; ');
      if (!/[.!?]»?$/.test(s)) s = s.replace(/[,;:\s]+$/, '') + '.';
      return s.charAt(0).toUpperCase() + s.slice(1);
    }).filter(Boolean).join(' ');
  }
  // Il testo in fondo al libro che si legge col livello l (una voce di «Che cosa non c'è»; x i suoi dati, campo il campo
  // del testo): intero con «Tutto», col passo di 'scopre' o di 'missione' compiuto, o se il suo 'spoiler' (0-2: il
  // livello da cui si legge intero, di serie 2) non supera il livello; se no in breve: 'breve', se i dati lo danno ('' per
  // non mostrarlo), o il testo senza le parentesi, che nei testi scritti a mano portano il dettaglio («Nessun mago vende
  // Aiuto né Armageddon (Armageddon lo dà un fuoco fatuo)» si legge «Nessun mago vende Aiuto né Armageddon», e da dove
  // viene Armageddon, il traguardo segreto «Il campione gratuito», resta per «Tutto»). Poi, sotto «Tutto», senza i nomi
  // che il livello non fa (senzaNomi). { testo, intero (si legge com'e' scritto) }
  function testoA(x, campo, l) {
    var t = String(x[campo] || ''), s = x.spoiler === undefined || x.spoiler === null ? 2 : +x.spoiler || 0;
    var pieno = l >= 2 || B.siScopre(x, bott.ctx.fatto) || s <= l, r = t;
    if (!pieno) {
      r = campo === 'testo' && typeof x.breve === 'string' ? x.breve :
        t.replace(/\s*\([^()]*\)/g, '').replace(/\s+([.,;:!?])/g, '$1').trim();
    }
    r = l >= 2 ? r : senzaNomi(r, bott.nascosti);
    return { testo: r, intero: r === t };
  }
  // Una prova nel gioco (k: «P-B3») si vede col livello l? Con «Tutto» si'; col passo di 'scopre' o 'missione'
  // compiuto si'; col suo 'spoiler' (0-2), se lo ha, quando non supera il livello; se no quando si vedono intere tutte le
  // voci che la citano (nella nota, nella formula, nella descrizione o nella
  // condizione: il libro di Snilwit di Dr Cat, voce di livello 1, cita P-B3); senza voci che la citano, solo con «Tutto»
  function provaVista(k, p, l) {
    if (l >= 2 || B.siScopre(p, bott.ctx.fatto)) return true;
    if (p.spoiler !== undefined && p.spoiler !== null) return (+p.spoiler || 0) <= l;
    var re = new RegExp('(^|[^\\w-])' + k.replace(/[.*+?^${}()|[\]\\]/g, '\\$&') + '(?![\\w-])'), citano = 0, viste = 0;
    bott.dati.botteghe.forEach(function (b) {
      (Array.isArray(b.voci) ? b.voci : []).forEach(function (v) {
        if (![v.nota, v.formula, v.descrizione, v.condizione].some(function (t) { return t && re.test(String(t)); })) return;
        citano++;
        if (B.vista(b, l, bott.ctx.noto, bott.ctx.fatto) !== 'piena') return;
        if (B.voci(b, l, bott.ctx.fatto).voci.some(function (y) { return y.v === v && y.modo === 'piena'; })) viste++;
      });
    });
    return citano > 0 && viste === citano;
  }
  // le ore al banco, a parole
  function oreAlBanco(b) { return B.testoOre(B.settimana(b, trovaPng(b.png), trovaPng)); }
  // «Adesso (le 10): aperta, chiude all'una.»; Dr Cat con Taynith «chiusa: secondo l'agenda Taynith è con lui…»
  function testoAdesso(b, q, l) {
    var a = q && q.ora !== null ? B.adesso(b, trovaPng(b.png), q, trovaPng) : null;
    if (!a) return '';
    var t = B.testoStato(a, !!a.compagnia && !(bott.ctx.noto(a.compagnia.con) || l === 2));
    return 'Adesso (' + oraTesto(q.ora) + (B.colGiorno(b, trovaPng(b.png), trovaPng) ? ' del ' + q.settimana + 'º giorno della settimana' : '') +
      '): ' + t + '.';
  }
  // una riga del listino: la voce in Pergamena con le sue note sotto (in Lettura, un blocco suo), il prezzo a destra e,
  // per cio' che la bottega compra, «compra a» in una colonna sua. modo 'nome': il solo nome, la missione non e' fatta
  function rigaListino(x, conCompra, l) {
    var v = x.v, compra = v.tipo === 'compra', nome = x.modo === 'nome';
    var note = nome ? ['si scopre con una missione'] : B.note(v, l, bott.ctx.fatto), cifra = nome ? '—' : B.cifra(v);
    return '<tr' + (nome ? ' class="solo-nome"' : '') + '><td class="voce-listino"><span class="cosa-voce">' + esc(B.cosa(v)) + '</span>' +
      (note.length ? '<span class="note-voce">' + esc(U6.maiuscola(note.join('; '))) + '.</span>' : '') + '</td>' +
      '<td class="numero" data-colonna="Prezzo">' + (compra ? '' : esc(cifra)) + '</td>' +
      (conCompra ? '<td class="numero" data-colonna="Compra a">' + (compra ? esc(cifra) : '') + '</td>' : '') + '</tr>';
  }
  function listino(x, l) {
    var conCompra = x.voci.some(function (y) { return y.v.tipo === 'compra'; }), nome = x.vista === 'anonima' ? '???' : x.b.nome;
    if (!x.voci.length) return '<p class="nota-grigia">' + (x.nascoste ? 'Il suo listino si scopre più avanti.' : 'Nessuna voce nel listino.') + '</p>';
    return '<div class="foglio-listino"><table class="tabella-scheda listino' + (conCompra ? ' con-compra' : '') + '"><caption class="nascosto">Il listino di ' + esc(nome) + ', in monete d\'oro</caption>' +
      '<thead><tr><th scope="col">Voce</th><th scope="col" class="numero">Prezzo</th>' + (conCompra ? '<th scope="col" class="numero">Compra a</th>' : '') + '</tr></thead><tbody>' +
      x.voci.map(function (y) { return rigaListino(y, conCompra, l); }).join('') + '</tbody></table></div>' +
      (x.nascoste ? '<p class="nota-grigia">' + (x.nascoste === 1 ? 'Un\'altra voce si scopre' : 'Altre ' + x.nascoste + ' voci si scoprono') +
        ' più avanti' + (l === 0 ? ', o col livello di spoiler «Prudente»' : ', o col livello di spoiler «Tutto»') + '.</p>' : '');
  }
  // la Mappa sul banco: la prima ora della settimana in cui apre, o dove sta. Per chi ha
  // l'agenda col giorno (o un vicino che ce l'ha: Dr Cat e Taynith) anche il giorno, che e' quello dell'ora i e non quello
  // della voce d'agenda che vale allora: la voce [12, 6] di Mandrake vale anche alle 0 del 1º giorno, e il 6º giorno a
  // mezzanotte Mandrake dorme altrove
  function sullaMappa(b) {
    var p = trovaPng(b.png), s = B.settimana(b, p, trovaPng), i = s.aperta.indexOf(true), v = s.voci && i >= 0 ? s.voci[i] : null;
    var d = B.posto(b, p, v), giorno = v && B.colGiorno(b, p, trovaPng) ? Math.floor(i / 24) + 1 : 0;
    if (!d) return '';
    return '<a href="index.php?' + (i >= 0 && s.voci ? 'ora=' + (i % 24) + '&amp;' + (giorno ? 'giorno=' + giorno + '&amp;' : '') : '') + 'png=' + b.png +
      '#' + d.z + '/6/' + d.x + '/' + d.y + '">sulla Mappa</a>';
  }
  function cartiglioBottega(x, q, l) {
    var b = x.b, id = 'n' + b.png, ins = B.insegna(b, bott.dati), anonima = x.vista === 'anonima', nome = anonima ? '???' : b.nome;
    // il mestiere (se i dati lo dicono, se no l'insegna) e la citta'; il posto preciso solo a chi si conosce
    var mestiere = !anonima && b.mestiere ? U6.maiuscola(String(b.mestiere)) : ins.nome;
    // la descrizione dell'insegna e' di tutte le botteghe con quell'insegna: senza i nomi che il livello non fa
    var descrizione = senzaNomi(ins.descrizione, bott.nascosti);
    var h = '<article class="bottega cartiglio" id="' + id + '" aria-labelledby="' + id + '-t">' +
      '<header class="testa-bottega"><span class="insegna-bottega">' + B.tesseraHtml(b, bott.dati, 1, bott.sprite) + '</span>' +
      '<div class="nome-bottega"><h3 id="' + id + '-t">' + esc(nome) + '</h3><p class="dove-bottega"' + (descrizione ? ' title="' + esc(descrizione) + '"' : '') + '>' +
      esc(mestiere + ' · ' + unisci(x.citta)) + '</p>' + (!anonima && b.luogo ? '<p class="luogo-bottega">' + esc(U6.maiuscola(String(b.luogo))) + '</p>' : '') +
      '</div></header>';
    // (la Mappa mostra comunque aperta o chiusa anche chi non si e' incontrato, col retino: qui non si dice che le ore
    // non si vedono)
    if (anonima) return h + '<p class="nota-grigia">Non l\'avete ancora incontrato: il listino si vede quando lo conoscete.</p></article>';
    var o = oreAlBanco(b), comp = B.testoCompagnia(b, trovaPng, function (n) { return !(l === 2 || bott.ctx.noto(n)); });
    h += '<p class="ore-bottega"><strong>Al banco</strong> ' + esc(o) + '.' +
      (comp ? ' ' + esc(U6.maiuscola(comp)) + '.' : '') + '</p>';
    var giro = testoGiro(x);
    if (giro) h += '<p class="giro-bottega"><strong>Viaggia</strong> ' + esc(giro) + '.</p>';
    var adesso = testoAdesso(b, q, l);
    if (adesso) h += '<p class="adesso-bottega">' + esc(adesso) + '</p>';
    h += listino(x, l);
    // le note della bottega e, con «Tutto», i difetti dell'originale che la riguardano
    var note = (Array.isArray(b.note) ? b.note : []).filter(function (n) { return n && n.testo && (+n.spoiler || 0) <= l; }).map(function (n) { return n.testo; })
      .concat(l === 2 && Array.isArray(bott.dati.difetti) ? bott.dati.difetti.filter(function (d) {
        return d && d.testo && [].concat(d.png).map(Number).indexOf(+b.png) >= 0;
      }).map(function (d) {
        return 'Difetto dell\'originale' + (d.stato ? ' (' + d.stato + ')' : '') + ': ' + d.testo;
      }) : []);
    note.forEach(function (n) { h += '<p class="nota-grigia nota-bottega">' + esc(n) + '</p>'; });
    if (bott.speso && bott.speso[b.png] > 0) {
      h += '<p class="spesa-bottega">Avete speso qui ' + esc(B.monete(bott.speso[b.png])) + ' <span class="nota-grigia">(il libro mastro di ScummVM)</span>.</p>';
    }
    var mappa = sullaMappa(b);
    return h + '<p class="collegamenti-bottega"><a href="personaggi.php#png=' + b.png + '">Nell\'album dei personaggi</a>' +
      (mappa ? ' · ' + mappa : '') + '</p></article>';
  }
  // «dove compro…»: le voci che contengono la ricerca nelle botteghe che si vedono, il prezzo al pezzo piu' basso in
  // cima (quelle col solo nome in fondo); sotto, chi la ricompra, chi paga di piu' in cima
  function doveSiTrova(q, visibili, l) {
    var compra = [], ricompra = [];
    visibili.forEach(function (x) {
      x.voci.forEach(function (y) {
        var v = y.v;
        if (!cercaBottega(q, testiVoce(v))) return;
        (v.tipo === 'compra' ? ricompra : compra).push({ x: x, y: y, u: y.modo === 'nome' ? null : B.unitario(y.v, l === 2) });
      });
    });
    if (!compra.length && !ricompra.length) return '';
    var ordina = function (verso) {
      return function (a, b) {
        if (a.u === null || b.u === null) return a.u === null ? (b.u === null ? 0 : 1) : -1;
        return verso * (a.u - b.u) || a.x.b.nome.localeCompare(b.x.b.nome, 'it');
      };
    };
    compra.sort(ordina(1));
    ricompra.sort(ordina(-1));
    var tabella = function (righe, titolo, colonna) {
      return '<table class="tabella-scheda tabella-dove"><caption>' + esc(titolo) + '</caption><thead><tr><th scope="col">Voce</th><th scope="col">Bottega</th>' +
        '<th scope="col" class="numero">' + colonna + '</th></tr></thead><tbody>' + righe.map(function (r) {
          var v = r.y.v, nome = r.y.modo === 'nome', note = nome ? [] : B.note(v, l, bott.ctx.fatto).filter(function (t) {
            return /^(la dozzina|ogni \d+|quant[ei] |a persona|si contratta)/.test(t);
          });
          return '<tr data-unitario="' + (r.u === null ? '' : r.u) + '"><td><span class="cosa-voce">' + esc(B.cosa(v)) + '</span>' + (note.length ? '<span class="note-voce">' + esc(U6.maiuscola(note.join('; '))) + '.</span>' : '') +
            '</td><td><a href="#n' + r.x.b.png + '" class="chi-dove">' + esc(r.x.b.nome) + '</a><span class="note-voce">' + esc(unisci(r.x.citta)) + '</span></td>' +
            '<td class="numero">' + esc(nome ? '—' : B.cifra(v)) + '</td></tr>';
        }).join('') + '</tbody></table>';
    };
    return '<section class="cartiglio dove-si-trova" id="n-dove" aria-label="Dove si trova">' +
      (compra.length ? tabella(compra, 'Dove si trova «' + q + '»: il prezzo più basso in cima', 'Prezzo') : '') +
      (ricompra.length ? tabella(ricompra, 'Chi lo compra: chi paga di più in cima', 'Paga') : '') + '</section>';
  }
  // i giri di denaro (D39 a) e i difetti dell'originale: solo con «Tutto». Un giro (genera_botteghe.py) ha la merce, chi
  // la vende al prezzo piu' basso («compra»: dove si compra) e chi la ricompra al piu' alto («rivende»), elenchi di
  // { png, nome, citta, prezzo al pezzo }, e il guadagno al pezzo; si legge anche la forma di un solo venditore
  function nomeGiro(g) {
    if (g.nome) return g.nome;
    var da = [].concat(g.compra || [])[0] || {}, vende = bott.dati.botteghe.filter(function (b) { return b.png === da.png; })[0];
    var v = vende && (vende.voci || []).filter(function (x) { return x.obj === g.obj && x.nome; })[0];
    return v ? v.nome : 'oggetto ' + g.obj;
  }
  function nomeDi(n) { var b = bott.dati.botteghe.filter(function (x) { return x.png === +n; })[0]; return b ? b.nome : 'PNG ' + n; }
  function chiGiro(lista) {
    return [].concat(lista || []).filter(function (x) { return x && x.png; }).map(function (x) {
      return '<a href="#n' + x.png + '" class="chi-giro">' + esc(x.nome || nomeDi(x.png)) + '</a><span class="note-voce">' +
        esc((x.citta ? x.citta + ', ' : '') + 'a ' + B.monete(x.prezzo)) + '</span>';
    }).join('');
  }
  function giri(l, indice, html) {
    var lista = l === 2 && Array.isArray(bott.dati.giri) ? bott.dati.giri : [];
    var difetti = l === 2 && Array.isArray(bott.dati.difetti) ? bott.dati.difetti.filter(function (d) { return d && d.testo; }) : [];
    if (lista.length) {
      indice.push('<li><a href="#n-giri">I giri di denaro</a></li>');
      html.push('<section class="cartiglio giri-botteghe" id="n-giri" aria-labelledby="n-giri-t"><h2 id="n-giri-t">I giri di denaro</h2>' +
        '<p class="nota-grigia">Dove una merce si compra a meno di quanto un altro la ricompra: è l\'economia di Ultima VI così com\'è, ' +
        'e il gioco li lascia. Si vedono solo col livello di spoiler «Tutto».</p>' +
        '<div class="foglio-listino"><table class="tabella-scheda tabella-giri"><caption class="nascosto">I giri di denaro, in monete d\'oro al pezzo</caption>' +
        '<thead><tr><th scope="col">Merce</th><th scope="col">Si compra da</th><th scope="col">Si rivende a</th><th scope="col" class="numero">Guadagno</th></tr></thead><tbody>' +
        lista.map(function (g) {
          var a = [].concat(g.compra || []), v = [].concat(g.rivende || g.vende || []);
          var guadagno = typeof g.guadagno === 'number' ? g.guadagno : (v[0] && a[0] ? (+v[0].prezzo || 0) - (+a[0].prezzo || 0) : '');
          return '<tr><td><span class="cosa-voce">' + esc(U6.maiuscola(nomeGiro(g))) + '</span>' +
            (g.stessa_citta ? '<span class="note-voce">Nella stessa città.</span>' : '') + '</td>' +
            '<td data-colonna="Si compra da">' + chiGiro(a) + '</td><td data-colonna="Si rivende a">' + chiGiro(v) + '</td>' +
            '<td class="numero" data-colonna="Guadagno">' + esc(guadagno) + '</td></tr>';
        }).join('') + '</tbody></table></div></section>');
    }
    if (difetti.length) {
      indice.push('<li><a href="#n-difetti">I difetti dell\'originale</a></li>');
      html.push('<section class="cartiglio giri-botteghe" id="n-difetti" aria-labelledby="n-difetti-t"><h2 id="n-difetti-t">I difetti dell\'originale</h2>' +
        '<p class="nota-grigia">I prezzi che nel gioco del 1990 non tornano, e se la versione italiana li ha corretti. Solo col livello di spoiler «Tutto».</p>' +
        '<ul class="elenco-botteghe">' + difetti.map(function (d) {
          var chi = [].concat(d.png || []).filter(Boolean).map(function (n) { return '<a href="#n' + n + '">' + esc(nomeDi(n)) + '</a>'; });
          return '<li>' + (chi.length ? chi.join(', ') + ': ' : '') + esc(d.testo) +
            (d.stato ? ' <span class="nota-grigia">(' + esc(d.stato) + ')</span>' : '') + '</li>';
        }).join('') + '</ul></section>');
    }
  }
  // Che cosa non c'e' (addestratori, traghetti, prezzi legati al karma...) e le prove nel gioco (il libro di Dr Cat),
  // in fondo, senza ricerca ne' filtri, ognuno col suo livello (D38 a). Sono testi scritti a mano che non stanno in una
  // bottega e possono dire cio' che lo spoiler nasconde: i nomi dei guaritori non incontrati, da dove viene Armageddon
  // (il traguardo segreto «Il campione gratuito»), il libro di Snilwit (voce di livello 1 di Dr Cat). Quindi:
  // - una voce di «Che cosa non c'è» si legge intera dal suo livello, sotto in breve e senza i nomi che il livello non
  //   fa (testoA): con «Prudente» «Nessun mago vende Aiuto né Armageddon», con «Nessuno» i guaritori senza nomi;
  // - una prova si vede col suo 'spoiler' e 'scopre', o se non li ha quando si vedono intere le voci che la citano
  //   (provaVista), e mai se fa il nome di chi il livello nasconde.
  // Le voci che non si vedono si contano, come quelle di una bottega, e si dice se qualcuna si legge in breve; se non se
  // ne vede nessuna la sezione non c'e'.
  function assentiEProve(l, indice, html) {
    var nomi = bott.nascosti, nascosti = 0, brevi = 0;
    var assenti = (Array.isArray(bott.dati.assenti) ? bott.dati.assenti : []).filter(function (a) { return a && (a.testo || a.cosa); }).map(function (a) {
      var cosa = testoA(a, 'cosa', l), testo = testoA(a, 'testo', l);
      if ((a.cosa && !cosa.testo) || (a.testo && !testo.testo)) { nascosti++; return null; }
      if (!cosa.intero || !testo.intero) brevi++;
      return { cosa: cosa.testo, testo: testo.testo };
    }).filter(Boolean);
    var prove = bott.dati.prove && typeof bott.dati.prove === 'object' ? Object.keys(bott.dati.prove).map(function (k) {
      return [k, bott.dati.prove[k]]; }).filter(function (x) {
      var p = x[1];
      if (!p || typeof p !== 'object') return false;
      var testi = [p.titolo, bottegaTestoProva(p.esito)];
      return provaVista(x[0], p, l) && testi.every(function (t) { return !t || senzaNomi(t, nomi) === String(t); });
    }) : [];
    if (assenti.length) {
      indice.push('<li><a href="#n-assenti">Che cosa non c\'è</a></li>');
      html.push('<section class="cartiglio giri-botteghe" id="n-assenti" aria-labelledby="n-assenti-t"><h2 id="n-assenti-t">Che cosa non c\'è</h2>' +
        '<ul class="elenco-botteghe">' + assenti.map(function (a) {
          return '<li>' + (a.cosa ? '<strong>' + esc(U6.maiuscola(String(a.cosa))) + '</strong>' + (a.testo ? ': ' : '') : '') + esc(a.testo || '') + '</li>';
        }).join('') + '</ul>' + (nascosti || brevi ? '<p class="nota-grigia">' + notaAssenti(brevi, nascosti) + '</p>' : '') + '</section>');
    }
    if (prove.length) {
      indice.push('<li><a href="#n-prove">Le prove nel gioco</a></li>');
      html.push('<section class="cartiglio giri-botteghe" id="n-prove" aria-labelledby="n-prove-t"><h2 id="n-prove-t">Le prove nel gioco</h2>' +
        prove.map(function (x) {
          var p = x[1];
          return '<p><strong>' + esc(x[0] + (p.titolo ? ': ' + p.titolo : '')) + '.</strong> ' + esc(bottegaTestoProva(p.esito)) + '</p>';
        }).join('') + '</section>');
    }
  }
  // «Una voce qui sopra si legge in breve: intera più avanti, o col livello di spoiler «Tutto».», «Un'altra si scopre
  // più avanti, …», o le due cose insieme
  function notaAssenti(brevi, nascosti) {
    var b = brevi === 1 ? 'una voce qui sopra si legge in breve' : brevi + ' voci qui sopra si leggono in breve';
    var n = nascosti === 1 ? 'un\'altra si scopre' : 'altre ' + nascosti + ' si scoprono';
    var t = brevi && nascosti ? b + ' e ' + n + ': tutto' : brevi ? b + ': ' + (brevi === 1 ? 'intera' : 'intere') : n;
    return U6.maiuscola(t) + ' più avanti, o col livello di spoiler «Tutto».';
  }
  function bottegaTestoProva(x) {
    if (x === null || x === undefined) return '';
    var t = typeof x === 'object' ? x.testo || x.esito || JSON.stringify(x) : String(x);
    return /[.!?]$/.test(t) ? t : t + '.';
  }
  function testaBotteghe(l) {
    var c = bott.ctx, q = momento();
    var partita = c.partita ? 'Le ore seguono la partita più recente' + (c.avatar ? ', di ' + c.avatar : '') +
      ': le voci d\'agenda legate a un giorno della settimana valgono solo quel giorno.' +
      (q.ora !== null && c.stato ? ' «Adesso» è l\'ultimo stato che il diario ha visto: ' + U6.dataGioco(c.stato.data, c.stato.ora) + '.' : '') :
      'Nessuna partita nel diario: «adesso» non c\'è.';
    var spesa = bott.speso && Object.keys(bott.speso).length ? ' «Avete speso qui» viene dal libro mastro della partita.' : '';
    return '<header class="testata-documento testata-botteghe"><img class="codex" src="assets/u6/scene/end-02.png" width="57" height="41" alt="">' +
      '<div><h1>Botteghe</h1><p class="nota-grigia">' + esc(INTESTAZIONI.botteghe) + '</p>' +
      '<p class="nota-grigia">' + esc(partita + spesa) + '</p>' +
      '<p class="nota-grigia livello-botteghe">Livello di spoiler: <strong>' + NOMI_SPOILER[l] + '</strong>. ' + esc([
        'Si vedono le botteghe di chi avete già incontrato; delle altre l\'insegna e la città. Le voci legate a una missione si scoprono col passo compiuto.',
        'Si vedono le botteghe ordinarie; le voci legate a una missione col solo nome finché non compi il passo, e le sorprese nascoste e contate.',
        'Si vede ogni bottega e ogni voce, anche i giri di denaro.'][l]) +
      ' <button type="button" class="come-link" data-apri-preferenze>Si cambia nelle Preferenze</button></p></div></header>';
  }
  function filtriBotteghe(visibili) {
    var ins = {}, citta = {};
    visibili.forEach(function (x) { var i = B.insegna(x.b, bott.dati); ins[i.chiave] = i.nome; x.filtro.forEach(function (c) { citta[c] = true; }); });
    var opz = function (valori, scelto) {
      return '<option value="">Tutte</option>' + valori.map(function (v) {
        return '<option value="' + esc(v[0]) + '"' + (v[0] === scelto ? ' selected' : '') + '>' + esc(v[1]) + '</option>';
      }).join('');
    };
    var lista = Object.keys(ins).map(function (k) { return [k, ins[k]]; }).sort(function (a, b) { return a[1].localeCompare(b[1], 'it'); });
    var citt = Object.keys(citta).sort(function (a, b) { return a.localeCompare(b, 'it'); }).map(function (c) { return [c, c]; });
    return '<div class="filtri-botteghe" role="group" aria-label="Filtri delle botteghe">' +
      '<label class="campo-bottega"><span>Insegna</span><select id="filtro-insegna">' + opz(lista, bott.insegna) + '</select></label>' +
      '<label class="campo-bottega"><span>Città</span><select id="filtro-citta">' + opz(citt, bott.citta) + '</select></label></div>';
  }
  function botteghe(q, indice, html) {
    if (bott.errore || !bott.dati) {
      html.push(intestazione('Botteghe', esc(INTESTAZIONI.botteghe)));
      html.push(bott.errore ? '<p class="vuoto">Il listino non c\'è ancora (' + esc(bott.errore) + ').</p>' :
        '<p class="caricamento" role="status"><span class="ankh-gira" aria-hidden="true"></span> Un momento…</p>');
      if (!bott.errore) caricaBotteghe().then(function () { if (documento === 'botteghe') disegna(); });
      return;
    }
    var l = livelloSpoiler(), visibili = botteghePerSpoiler(l), mom = momento();
    bott.nascosti = nomiNascosti(l);
    // un filtro che non c'e' piu' (un altro livello, un altro listino) si toglie
    if (bott.insegna && !visibili.some(function (x) { return B.insegna(x.b, bott.dati).chiave === bott.insegna; })) bott.insegna = '';
    if (bott.citta && !visibili.some(function (x) { return x.filtro.indexOf(bott.citta) >= 0; })) bott.citta = '';
    html.push(testaBotteghe(l));
    html.push(filtriBotteghe(visibili));
    var filtrate = visibili.filter(function (x) {
      return (!bott.insegna || B.insegna(x.b, bott.dati).chiave === bott.insegna) && (!bott.citta || x.filtro.indexOf(bott.citta) >= 0);
    });
    var dove = q ? doveSiTrova(q, filtrate, l) : '';
    if (dove) { html.push(dove); indice.push('<li><a href="#n-dove">Dove si trova «' + esc(q) + '»</a></li>'); }
    var mostrate = filtrate.filter(function (x) {
      return !q || cercaBottega(q, [x.vista === 'anonima' ? '' : x.b.nome, x.filtro.join(' '), B.insegna(x.b, bott.dati).nome]) ||
        x.voci.some(function (y) { return cercaBottega(q, testiVoce(y.v)); });
    });
    // per citta': quella della bottega (chi viaggia sta sotto la sua, col giro nel cartiglio), o col filtro quella scelta
    var perCitta = {};
    mostrate.forEach(function (x) { var c = bott.citta || x.b.citta; (perCitta[c] = perCitta[c] || []).push(x); });
    Object.keys(perCitta).sort(function (a, b) { return a.localeCompare(b, 'it'); }).forEach(function (c) {
      var lista = perCitta[c].sort(function (a, b) {
        return (a.vista === 'anonima') - (b.vista === 'anonima') || (a.vista === 'anonima' ? 0 : a.b.nome.localeCompare(b.b.nome, 'it'));
      });
      indice.push('<li><a href="#' + idCitta(c) + '">' + esc(c) + '</a> <small class="libretto">(' + lista.length + ')</small><ul>' +
        lista.map(function (x) { return '<li><a href="#n' + x.b.png + '">' + esc(x.vista === 'anonima' ? '???' : x.b.nome) + '</a></li>'; }).join('') + '</ul></li>');
      html.push('<h2 class="titolo-citta" id="' + idCitta(c) + '">' + esc(c) + '</h2>');
      lista.forEach(function (x) { html.push(cartiglioBottega(x, mom, l)); });
    });
    var nascoste = bott.dati.botteghe.length - visibili.length;
    if (!mostrate.length) html.push('<p class="vuoto">Nessuna bottega per questa ricerca' + (bott.insegna || bott.citta ? ' con questi filtri' : '') + '.</p>');
    if (nascoste && !q && !bott.insegna && !bott.citta) {
      html.push('<p class="nota-grigia">' + (nascoste === 1 ? 'Un\'altra bottega si scopre' : 'Altre ' + nascoste + ' botteghe si scoprono') +
        ' più avanti, o con un livello di spoiler più alto.</p>');
    }
    if (!q && !bott.insegna && !bott.citta) { giri(l, indice, html); assentiEProve(l, indice, html); }
  }

  // --- disegno ------------------------------------------------------------------------------------------------
  // il libro scelto: sfilato, la sola scheda raggiungibile col tasto Tab, e il nome del testo
  function segnaDorsi() {
    el('scelta-documento').querySelectorAll('[data-doc]').forEach(function (b) {
      var scelto = b.dataset.doc === documento;
      b.classList.toggle('attivo', scelto);
      b.setAttribute('aria-selected', scelto ? 'true' : 'false');
      b.tabIndex = scelto ? 0 : -1;
    });
    el('testo-manuale').setAttribute('aria-labelledby', 'dorso-' + documento);
    el('cerca-manuale').placeholder = SEGNAPOSTO[documento] || 'Cerca nel testo...';
  }

  function disegna() {
    var q = el('cerca-manuale').value.trim(), indice = [], html = [];
    segnaDorsi();
    if (documento === 'compendio') {
      html.push(intestazione(dati.compendio.titolo, INTESTAZIONI.compendio));
      compendio(q, indice, html);
    } else if (documento === 'uso') {
      html.push(intestazione(dati.uso.titolo, INTESTAZIONI.uso));
      uso(q, indice, html);
    } else if (documento === 'bestiario') {
      html.push(intestazione('Bestiario', INTESTAZIONI.bestiario));
      bestiario(q, indice, html);
    } else if (documento === 'quiz') {
      quiz(q, indice, html);
    } else if (documento === 'botteghe') {
      botteghe(q, indice, html);
    } else {
      scummvm(q, indice, html);
    }
    // senza risultati: il messaggio (le domande, le differenze e le botteghe scrivono il loro)
    if (!indice.length && ['quiz', 'scummvm', 'botteghe'].indexOf(documento) < 0) html.push('<p class="vuoto">Nessun risultato per questa ricerca.</p>');
    el('voci-indice').innerHTML = indice.join('') || (documento === 'quiz' || (documento === 'botteghe' && !bott.dati) ? '' : '<li class="vuoto">Nessun risultato.</li>');
    el('testo-manuale').innerHTML = html.join('');
    mostraRisposte(false);
  }

  // cambia documento; sul telefono, se il testo e' gia' passato sopra, ci si torna all'inizio
  function scegli(doc) {
    documento = doc;
    U6.scrivi('manuale.doc', documento);
    disegna();
    var t = el('testo-manuale');
    t.scrollTop = 0;
    var pagina = t.closest('.pagina');
    if (pagina && t.getBoundingClientRect().top < pagina.getBoundingClientRect().top) t.scrollIntoView();
  }

  el('scelta-documento').addEventListener('click', function (e) {
    var b = e.target.closest('[data-doc]');
    if (!b) return;
    scegli(b.dataset.doc);
  });
  // i dorsi sono schede: frecce, Inizio e Fine scelgono il libro e ci portano il fuoco
  el('scelta-documento').addEventListener('keydown', function (e) {
    var dorsi = Array.prototype.slice.call(el('scelta-documento').querySelectorAll('[data-doc]'));
    var i = dorsi.indexOf(e.target.closest('[data-doc]')), j = -1;
    if (i < 0) return;
    if (e.key === 'ArrowDown' || e.key === 'ArrowRight') j = (i + 1) % dorsi.length;
    else if (e.key === 'ArrowUp' || e.key === 'ArrowLeft') j = (i + dorsi.length - 1) % dorsi.length;
    else if (e.key === 'Home') j = 0;
    else if (e.key === 'End') j = dorsi.length - 1;
    if (j < 0) return;
    e.preventDefault();
    scegli(dorsi[j].dataset.doc);
    dorsi[j].focus();
  });
  el('cerca-manuale').addEventListener('input', disegna);
  ['mostra-inglese', 'mostra-scansione'].forEach(function (id) {
    el(id).checked = U6.leggi('manuale.' + id, el(id).checked);
    el(id).addEventListener('change', function () { U6.scrivi('manuale.' + id, this.checked); disegna(); });
  });
  el('testo-manuale').addEventListener('change', function (e) {
    if (e.target.id === 'rivela-risposte') mostraRisposte(e.target.checked);
    // i filtri delle botteghe: il libro si ridisegna, e il fuoco torna sulla tendina
    if (e.target.id === 'filtro-insegna' || e.target.id === 'filtro-citta') {
      var id = e.target.id;
      if (id === 'filtro-insegna') bott.insegna = e.target.value; else bott.citta = e.target.value;
      U6.scrivi('manuale.botteghe.' + (id === 'filtro-insegna' ? 'insegna' : 'citta'), e.target.value);
      disegna();
      if (el(id)) el(id).focus();
    }
  });
  // lo spoiler cambiato (dalle Preferenze, da un altro dispositivo): le botteghe si ridisegnano
  document.addEventListener('u6:spoiler', function () { if (documento === 'botteghe' && dati) disegna(); });

  // --- le ancore -------------------------------------------------------------------------------------------
  // L'ancora sceglie il documento in cui sta la sua sezione (gli id che scrivono compendio(), uso(), bestiario(), quiz()
  // e scummvm()): il documento si apre senza ricordarlo come scelto (resta quello dei dorsi), la ricerca che nasconde la
  // sezione si svuota, e la sezione torna in vista
  var ANCORE = [[/^b\d+$/, 'bestiario'], [/^p\d+(-\d+)?$/, 'compendio'], [/^u\d+$/, 'uso'], [/^q-/, 'quiz'], [/^m-/, 'scummvm'],
    [/^n(\d+$|c-|-)/, 'botteghe']];
  function documentoDi(id) {
    for (var i = 0; i < ANCORE.length; i++) if (ANCORE[i][0].test(id)) return ANCORE[i][1];
    return null;
  }
  function vaiAllAncora() {
    var id = '';
    try { id = decodeURIComponent((location.hash || '').slice(1)); } catch (e) { return; }
    if (!id || !dati) return;
    var doc = documentoDi(id);
    // le botteghe arrivano la prima volta che servono: prima i dati, poi l'ancora
    if (doc === 'botteghe' && !bott.dati && !bott.errore) {
      caricaBotteghe().then(vaiAllAncora);
      return;
    }
    if (doc && doc !== documento) {
      documento = doc;
      el('cerca-manuale').value = '';
      disegna();
    }
    var t = document.getElementById(id);
    if (!t && el('cerca-manuale').value) {
      el('cerca-manuale').value = '';
      disegna();
      t = document.getElementById(id);
    }
    // una bottega che i filtri nascondono: i filtri si tolgono
    if (!t && doc === 'botteghe' && (bott.insegna || bott.citta)) {
      bott.insegna = bott.citta = '';
      disegna();
      t = document.getElementById(id);
    }
    if (t) t.scrollIntoView();
  }
  window.addEventListener('hashchange', vaiAllAncora);

  // l'indice sul telefono: chiuso, si apre col pulsante e si richiude scegliendo una voce
  function apriIndice(si) {
    el('apri-indice').setAttribute('aria-expanded', si ? 'true' : 'false');
    el('indice-manuale').classList.toggle('indice-aperto', si);
  }
  el('apri-indice').addEventListener('click', function () { apriIndice(this.getAttribute('aria-expanded') !== 'true'); });
  el('voci-indice').addEventListener('click', function (e) { if (e.target.closest('a') && telefono()) apriIndice(false); });

  segnaDorsi();   // subito, mentre arrivano i dati
  Promise.all([U6.dati('manuale'), U6.dati('incantesimi')]).then(function (r) {
    dati = r[0];
    creature = r[1].creature;
    disegna();
    vaiAllAncora();
  });
}());
