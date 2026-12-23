/* L'epilogo «Che ne è stato di Britannia» (onda 2 dell'audit del 15/12/2026): il disegno delle schede, comune alla
   pagina delle Virtù (virtu.php, assets/virtu.js) e alla «Cronaca dell'Avatar» stampabile (cronaca_avatar.js). I dati
   vengono da api.php?azione=epilogo (inc/api_epilogo.php), che valuta le condizioni di dati/epiloghi.json e manda i
   testi solo a finale visto, o in anteprima chiesta con lo spoiler «Tutto»: qui non si decide niente sullo spoiler, si
   disegna cio' che e' arrivato. Le schede dei fili mai presi in mano (esito 'mai') arrivano solo con «Tutto» e stanno
   in fondo, fra «Le strade non prese».
   U6.Epilogo.html(epilogo, opzioni): l'HTML dell'epilogo (stringa: le schede hanno titoli h3, sotto l'h2 di chi la
   mette nella pagina), con opzioni.stampa senza la scena del finale. U6.Epilogo.ESITI: le etichette degli esiti. */
(function () {
  'use strict';
  var U6 = window.U6, esc = U6.esc;
  var ESITI = {
    chiuso: 'Filo annodato',
    lasciato: 'Rimasto a metà',
    amaro: 'Chiuso con amarezza',
    mai: 'Strada non presa'
  };
  // la compagnia al Codex (onda 4): chi c'era, ognuno col suo ritratto e una sua battuta, e chi mancava
  function elencoNomi(n) { return n.length < 2 ? n.join('') : n.slice(0, -1).join(', ') + ' e ' + n[n.length - 1]; }
  function compagnia(c) {
    if (!c) return '';
    var riga = function (inizio, nomi) { return nomi && nomi.length ? '<p class="mancavano-epilogo">' + inizio + ': ' + esc(elencoNomi(nomi)) + '.</p>' : ''; };
    return (c.presenti && c.presenti.length ? '<ul class="compagnia-epilogo">' + c.presenti.map(function (m) {
      return '<li><img class="ritratto-epilogo" src="assets/u6/ritratti/' + String(m.n).padStart(3, '0') + '.png" width="56" height="64" alt="">' +
        '<div><strong>' + esc(m.nome) + '</strong>' + (m.voce ? '<q>' + esc(m.voce) + '</q>' : '') + '</div></li>';
    }).join('') + '</ul>' : '') +
      riga('Chi aveva viaggiato con voi, e quel giorno mancava', c.mancavano) +
      riga('Chi è caduto lungo la strada, e non si è rialzato', c.caduti);
  }
  // una scheda: i fili nell'ordine del file (la storia), le strade non prese in fondo (html())
  function scheda(s, opz) {
    var h = 'h3';
    // il ritratto del personaggio (assets/u6/ritratti/NNN.png, come l'album), o una scena del finale (fuori di stampa)
    var ritratto = typeof s.ritratto === 'number' ? '<img class="ritratto-epilogo" src="assets/u6/ritratti/' +
      String(s.ritratto).padStart(3, '0') + '.png" width="56" height="64" alt="">' :
      s.scena && /^end-[0-9]{2}$/.test(s.scena) && !opz.stampa ? '<img class="scena-scheda-epilogo" src="assets/u6/scene/' + s.scena +
      '.png" width="320" height="200" alt="">' : '';
    var voce = s.voce ? '<blockquote class="voce-epilogo"><p>«' + esc(s.voce.replace(/^"|"$/g, '')) + '»</p>' +
      (s.chi ? '<footer>' + esc(s.chi) + '</footer>' : '') + '</blockquote>' : '';
    return '<article class="scheda-epilogo esito-' + esc(s.esito) + (s.compagnia ? ' con-compagnia' : '') + '" id="filo-' + esc(s.id) + '">' + ritratto +
      '<div class="corpo-scheda-epilogo"><' + h + '>' + esc(s.titolo) + '</' + h + '>' +
      '<p class="luogo-epilogo">' + (s.luogo ? esc(s.luogo) + ' · ' : '') + '<span class="esito-epilogo">' + esc(ESITI[s.esito] || s.esito) +
      '</span></p><p>' + esc(s.testo) + '</p>' + compagnia(s.compagnia) + voce + '</div></article>';
  }
  function html(ep, opzioni) {
    var opz = opzioni || {};
    if (!ep || !Array.isArray(ep.schede)) return '';
    var fatte = ep.schede.filter(function (s) { return s.esito !== 'mai'; });
    var mai = ep.schede.filter(function (s) { return s.esito === 'mai'; });
    var conta = { chiuso: 0, lasciato: 0, amaro: 0 };
    fatte.forEach(function (s) { if (conta[s.esito] !== undefined) conta[s.esito]++; });
    var out = '';
    if (ep.apertura) {
      out += '<div class="apertura-epilogo">' + (opz.stampa ? '' : '<img class="scena-epilogo" src="assets/u6/scene/end-07.png" width="320" height="200" ' +
        'alt="La camera del Codex: l\'altare d\'oro fra i due sostegni delle lenti">') + '<p>' + esc(ep.apertura) + '</p></div>';
    }
    out += '<p class="bilancio-epilogo">' + esc([
      conta.chiuso + (conta.chiuso === 1 ? ' filo annodato' : ' fili annodati'),
      conta.lasciato + (conta.lasciato === 1 ? ' rimasto a metà' : ' rimasti a metà'),
      conta.amaro + (conta.amaro === 1 ? ' chiuso con amarezza' : ' chiusi con amarezza')
    ].join(', ')) + '.</p>';
    out += '<div class="schede-epilogo">' + fatte.map(function (s) { return scheda(s, opz); }).join('') + '</div>';
    if (mai.length) {
      out += '<section class="strade-non-prese"><h3>Le strade non prese</h3>' +
        '<p class="nota-grigia">Con lo spoiler «Tutto»: i fili che in questa partita non avete mai preso in mano.</p>' +
        '<div class="schede-epilogo">' + mai.map(function (s) { return scheda(s, opz); }).join('') + '</div></section>';
    }
    if (ep.chiusura) out += '<p class="chiusura-epilogo">' + esc(ep.chiusura) + '</p>';
    return out;
  }
  U6.Epilogo = { html: html, ESITI: ESITI };
}());
