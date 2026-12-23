/* «Quando vi perdete» (guida.php, onda 4): tre gradini, una domanda, un indizio, la strada, da api.php?azione=smarriti.
   1. la domanda: le persone con cui si e' parlato e le parole evidenziate che nessuno ha ancora chiesto loro (solo cose
      gia' viste: si mostra a ogni livello di spoiler);
   2. l'indizio: si sceglie una missione aperta e se ne legge il primo indizio (dati/indizi.json), come nel Diario;
   3. la strada: solo a chi la chiede, l'indizio piu' chiaro, con «Tutto» anche «Che cosa fare», il posto e «Come ci
      arrivo» sulla Mappa.
   Con «Nessuno» gli ultimi due gradini restano chiusi e dicono come aprirli. */
(function () {
  'use strict';
  var esc = U6.esc, el = U6.el;
  var risposta = null, scelto = '', strada = null, giro = 0;

  function parola(p) { return '<span class="parola-chiave">' + esc(p) + '</span>'; }
  function preferenze(testo) {
    return '<p class="vuoto">' + testo + ' <button type="button" class="come-link" data-apri-preferenze aria-haspopup="dialog">Si cambia nelle Preferenze</button></p>';
  }

  function domanda() {
    var d = risposta.domande;
    el('gradino-domanda').innerHTML = d.length ?
      '<p>A queste persone avete già parlato, e hanno messo in evidenza parole che non avete ancora chiesto.</p><ul class="domande">' + d.map(function (x) {
        // chi non ha ancora detto il suo nome si riconosce dall'aspetto; la scheda e la strada lo direbbero, e non si offrono
        return '<li>' + (x.noto ? '<a href="personaggi.php#png=' + (+x.npc) + '">' + esc(x.nome) + '</a>' : esc(U6.maiuscola(x.nome))) + ': ' + x.parole.map(parola).join(', ') +
          (!x.noto ? '' : x.compagno ? ' <span class="nota-grigia">viaggia con voi</span>' : ' <a class="ci-arrivo" href="index.php?strada=png:' + (+x.npc) + '" aria-label="' +
            esc('Come ci arrivo: ' + x.nome) + '">Come ci arrivo</a>') + '</li>';
      }).join('') + '</ul>' :
      '<p>Non avete lasciato domande in sospeso. Andate da qualcuno che non conoscete e chiedete ' + parola('nome') + ' e ' + parola('lavoro') +
        ': <a href="personaggi.php">chi avete incontrato</a> lo dicono i Personaggi.</p>';
  }

  function indizio() {
    var e = el('gradino-indizio'), p = risposta.passi, s = p.filter(function (x) { return x.chiave === scelto; })[0];
    if (!risposta.spoiler) { e.innerHTML = preferenze('Con lo spoiler su «Nessuno» qui non si dice altro.'); return; }
    if (!p.length) { e.innerHTML = '<p class="vuoto">Nessuna missione aperta: le avete compiute tutte.</p>'; return; }
    e.innerHTML = '<p>Quale missione vi ha fermato?</p><ul class="missioni-guida">' + p.map(function (x) {
      return '<li><button type="button" class="come-link" data-passo="' + esc(x.chiave) + '" aria-pressed="' + (x.chiave === scelto) + '">' + esc(x.titolo) +
        '</button> <span class="spento">' + esc(x.conto) + '</span>' +
        (x === s ? '<p class="indizio-guida">' + esc(x.indizio || 'Per questo passo non c\'è ancora un indizio.') + '</p>' : '') + '</li>';
    }).join('') + '</ul>';
  }

  function ilPosto() {
    var e = el('gradino-strada'), p = risposta.passi.filter(function (x) { return x.chiave === scelto; })[0];
    if (!risposta.spoiler) { e.innerHTML = '<p class="vuoto">Si apre dopo l\'indizio.</p>'; return; }
    if (!p) { e.innerHTML = '<p class="vuoto">Scegliete prima una missione.</p>'; return; }
    if (!strada) {
      e.innerHTML = '<p><button type="button" id="chiedi-strada">Ditemi dove andare</button></p>';
      return;
    }
    if (strada === 'attesa') { e.innerHTML = '<p class="caricamento" role="status"><span class="ankh-gira" aria-hidden="true"></span> Un momento…</p>'; return; }
    if (strada === 'guasto') { e.innerHTML = '<p class="errore-modulo" role="alert">Non si è potuto chiedere: riprovate.</p><p><button type="button" id="chiedi-strada">Ditemi dove andare</button></p>'; return; }
    var d = strada.dove, dove = d ? [d.nome ? (d.png !== null ? 'Da ' : '') + d.nome : '', d.ore || ''].filter(Boolean).join(', ') : '';
    e.innerHTML = '<div id="esito-strada" tabindex="-1">' + (strada.chiaro ? '<p>' + esc(strada.chiaro) + '</p>' : '') +
      (strada.fare ? '<p><span class="etichetta-fare">Che cosa fare:</span> ' + esc(strada.fare) + '</p>' : '') +
      (dove ? '<p class="spento">' + esc(U6.maiuscola(dove)) + '.</p>' : '') +
      '<p class="azioni-guida">' + (d ? '<a class="mostratemelo" href="index.php?strada=passo:' + esc(strada.chiave) + '">Come ci arrivo</a> ' :
        '<span class="vuoto">Questo passo non ha un posto solo.</span> ') +
      '<a href="diario.php#prossimo-' + esc(strada.chiave.split('/')[0]) + '">Nel Diario</a></p></div>';
  }

  function disegna() { domanda(); indizio(); ilPosto(); }

  function carica() {
    var g = ++giro;
    el('gradino-domanda').setAttribute('aria-busy', 'true');
    U6.api('smarriti').then(function (r) {
      if (g !== giro) return;
      if (!r || r.errore || !Array.isArray(r.domande) || !Array.isArray(r.passi)) throw new Error('smarriti');
      risposta = r; strada = null;
      if (!r.passi.some(function (x) { return x.chiave === scelto; })) scelto = '';
      el('gradino-domanda').removeAttribute('aria-busy');
      disegna();
    }).catch(function () {
      if (g !== giro) return;
      el('gradino-domanda').removeAttribute('aria-busy');
      el('gradino-domanda').innerHTML = '<p class="errore-modulo" role="alert">La cronaca non risponde: riprovate tra poco. Intanto c\'è il <a href="diario.php">Diario</a>.</p>';
      el('gradino-indizio').innerHTML = el('gradino-strada').innerHTML = '';
    });
  }

  function chiedi() {
    var chiave = scelto;
    strada = 'attesa'; ilPosto();
    U6.api('smarriti', null, { passo: chiave }).then(function (r) {
      if (chiave !== scelto) return;
      strada = r && !r.errore && !r.coperto ? r : 'guasto';
      ilPosto();
      var f = el('esito-strada'); if (f) f.focus();
    }, function () { if (chiave === scelto) { strada = 'guasto'; ilPosto(); } });
  }

  el('perdete').addEventListener('click', function (e) {
    var b = e.target.closest('[data-passo]');
    if (b) {
      scelto = scelto === b.dataset.passo ? '' : b.dataset.passo; strada = null;
      indizio(); ilPosto();
      var f = el('gradino-indizio').querySelector('[data-passo="' + b.dataset.passo + '"]'); if (f) f.focus();
    } else if (e.target.closest('#chiedi-strada')) chiedi();
  });
  document.addEventListener('u6:spoiler', carica);
  // l'ancora dopo i caratteri e le figure: la voce chiesta resta in vista
  window.addEventListener('load', function () { var t = location.hash.length > 1 && document.getElementById(location.hash.slice(1)); if (t) t.scrollIntoView(); });
  carica();
}());
