/* Biblioteca dell'Avatar (biblioteca.php; onda 2 dell'audit del 15/12/2026). Quattro libri sullo scaffale:
   - «I testi letti»: i 128 testi del gioco (dati/libri.json), per luogo o per tipo; ognuno si legge qui solo dopo
     averlo letto in gioco (l'evento 'lettura', il cubo 'letture'), con quante volte e la prima volta dove e quando.
     Le scritte fra < > nel carattere del gioco (U6 Rune: maiuscole runiche, minuscole gargoyle), la traduzione &...&
     sotto, come nella Mappa. In cima «Le collezioni» (onda 4): le lapidi di Beth, la Galleria, le Cripte, le vie, gli
     scaffali del Lycaeum, ognuna con le sue caselle (piena: porta al testo; vuota: la sagoma di cio' che manca).
   - «Taccuino dei mantra»: gli otto mantra, le sillabe dei tre principi gargoyle, le parole gargoyle tradotte, i
     mantra falsi e per burla. Si riempie solo con le righe che i personaggi hanno detto nelle conversazioni
     registrate (o con i testi letti), e dice chi li ha insegnati; un mantra pronunciato a un santuario (meditazione,
     campo dissolto) e' noto anche senza averlo sentito.
   - «Canzoniere»: le canzoni e le rime dei personaggi come la partita le ha registrate, «Pietre», gli strumenti
     suonati, le strofe del bardo al bivacco.
   - «Cronologia di Britannia» (onda 4): le ere nell'ordine della storia, coi libri che le raccontano e le voci di chi
     se le ricorda, come la partita le ha sentite. Le note sui legami con gli altri Ultima stanno a parte, chiuse.
   Spoiler (COMPONENTI.md §5): con «Nessuno» solo cio' che si e' letto o sentito, il resto contato in tutto; con
   «Prudente» lo stesso, contato per tipo; con «Tutto» anche il resto, spento e segnato «non ancora letto» o «non
   ancora sentito» (delle canzoni non sentite il titolo e chi le canta, non le parole, che vengono dalla partita).
   Delle collezioni con «Nessuno» si vedono solo quelle cominciate; con «Prudente» tutte, con le caselle vuote mute; con
   «Tutto» anche il titolo e il luogo di cio' che manca. La Cronologia arriva dall'API gia' passata per lo spoiler (le
   note solo da «Prudente»): cambiato il livello, la si richiede.
   Dati: dati/biblioteca.json (strumenti/genera_biblioteca.py), dati/libri.json, api.php?azione=biblioteca. */
(function () {
  'use strict';
  var el = U6.el, esc = U6.esc;

  var NOMI_SPOILER = ['Nessuno', 'Prudente', 'Tutto'];
  var SEGNAPOSTO = { testi: 'Cerca nei testi letti...', taccuino: 'Cerca nel taccuino...', canzoniere: 'Cerca nel canzoniere...',
    cronologia: 'Cerca nella cronologia...' };
  var GIRO = 30000;   // la partita si rilegge ogni 30 secondi a pagina visibile (U6.giro: piu' piano a gioco spento)

  // il libro: quello dell'indirizzo (biblioteca.php#taccuino, per i collegamenti dalle altre pagine), se no l'ultimo scelto
  var documento = SEGNAPOSTO[location.hash.slice(1)] ? location.hash.slice(1) : U6.leggi('biblioteca.doc', 'testi');
  if (!SEGNAPOSTO[documento]) documento = 'testi';
  var ordine = U6.leggi('biblioteca.ordine', 'luogo') === 'tipo' ? 'tipo' : 'luogo';
  var B = null, L = {}, P = null, ultimaRisposta = '', guasto = false;
  // la partita: quella dell'indirizzo (?partita=N), se no quella giocata per ultima
  var partitaChiesta = (/[?&]partita=(\d+)/.exec(location.search) || [])[1];

  // --- aiuti ----------------------------------------------------------------------------------------------------
  function conta(n, uno, tanti) { return n === 1 ? 'una ' + uno : n + ' ' + tanti; }
  function volte(n) { return n === 1 ? 'una volta' : n + ' volte'; }
  // «15/12/2026, 10:20 · 4 luglio 161, ore 9:46 · a Moonglow»
  function quando(p) {
    if (!p) return '';
    var g = /^(\S+)\s+(\S+)$/.exec(p.gioco || '');
    var parti = [];
    if (p.reale) parti.push(U6.dataReale(p.reale));
    if (g) parti.push(U6.dataGioco(g[1], g[2]));
    if (p.luogo) parti.push(p.luogo);
    return parti.join(' · ');
  }
  function piano(s) { return U6.normalizza(String(s || '')); }
  // una scritta nel carattere del gioco: maiuscole runiche, minuscole gargoyle; solo ASCII (U6 Rune non ha altro),
  // senza accenti ma col maiuscolo e il minuscolo com'erano (U6.rune() farebbe tutto runico)
  function scritta(t, classe) {
    var ascii = String(t).normalize('NFD').replace(/[̀-ͯ]/g, '').replace(/[^\x20-\x7e\n]/g, '');
    return '<span class="testo-rune' + (classe ? ' ' + classe : '') + '" role="img" aria-label="' + esc(t) + '">' +
      esc(ascii).replace(/\n/g, '<br>') + '</span>';
  }
  // il testo di un libro come lo mostra la Mappa (app.js, testoLibro): <...> nel carattere del gioco, &...& la traduzione
  function testoLibro(t) {
    return String(t).split(/(<[^>]*>|&[^&]*&)/).map(function (pezzo) {
      if (pezzo.charAt(0) === '<' && pezzo.slice(-1) === '>') return scritta(pezzo.slice(1, -1));
      if (pezzo.length > 1 && pezzo.charAt(0) === '&' && pezzo.slice(-1) === '&') {
        return '<span class="traduzione">' + esc(pezzo.slice(1, -1).trim()) + '</span>';
      }
      return esc(pezzo);
    }).join('');
  }
  // un titolo in rune ha accanto la lettura in chiaro (il gioco mostra solo le rune: qui si cerca e si scorre)
  function titoloDi(v) {
    return v.runico ? scritta(v.titolo) + ' <span class="in-chiaro">' + esc(U6.maiuscola(v.titolo.toLowerCase())) + '</span>' : esc(v.titolo);
  }
  function tipoDi(id) { return (B.tipi || []).filter(function (t) { return t.id === id; })[0] || { id: id, nome: id, uno: id, tessera: 690 }; }
  function sentita(id) { return P && P.sentite && P.sentite[id] || null; }
  function letto(k) { return P && P.letture && P.letture[k] || null; }
  function idSicuro(s) { return 'b-' + piano(s).replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, ''); }
  // «Altre 3 voci si scoprono…»: cio' che il livello non mostra, contato
  function nascoste(n, cosa) {
    if (!n) return '';
    return '<p class="nota-grigia">' + (n === 1 ? 'Un\'altra ' + cosa[0] + ' si scopre' : 'Altre ' + n + ' ' + cosa[1] + ' si scoprono') +
      ' più avanti, o con lo spoiler «Tutto» <button type="button" class="come-link" data-apri-preferenze aria-haspopup="dialog">(Preferenze)</button>.</p>';
  }
  function rigaSpoiler(l, testi) {
    return '<p class="nota-grigia riga-spoiler">Livello di spoiler: <strong>' + NOMI_SPOILER[l] + '</strong>. ' + esc(testi[l]) +
      ' <button type="button" class="come-link" data-apri-preferenze aria-haspopup="dialog">Si cambia nelle Preferenze</button></p>';
  }
  function intestazione(titolo, tessera, righe) {
    return '<header class="testata-documento"><span class="sigillo-libro" aria-hidden="true">' + U6.tesseraHtml(tessera) + '</span><div><h1>' +
      esc(titolo) + '</h1>' + righe.join('') + '</div></header>';
  }
  function senzaPartita() {
    if (guasto) return '<p class="avviso">La cronaca non risponde: si vede solo ciò che non dipende dalla partita. Riprovo fra poco.</p>';
    if (!P || !P.partita) return '<p class="nota-grigia">Nessuna partita nel diario, per ora: la biblioteca si riempie mentre giocate.</p>';
    return '';
  }
  function cercato(q, testi) {
    if (!q) return true;
    var t = piano(testi.join('\n'));
    return piano(q).split(/\s+/).filter(Boolean).every(function (p) { return t.indexOf(p) >= 0; });
  }

  // --- I testi letti ----------------------------------------------------------------------------------------------
  function testi(q, l, indice, html) {
    var tutti = Object.keys(B.testi || {}).sort(function (a, b) { return a - b; });
    var letti = tutti.filter(function (k) { return letto(k); });
    var visibili = l === 2 ? tutti : letti;
    html.push(intestazione('I testi letti', 690, [
      '<p class="nota-grigia">Libri, pergamene, insegne, lapidi e quadri di Britannia: ognuno si legge qui dopo che l\'avete letto in gioco (Guarda, o Usa su un libro).</p>',
      '<p class="riassunto-testi">' + (P && P.partita ? 'Avete letto <strong>' + letti.length + '</strong> dei ' + tutti.length + ' testi.' : '') + '</p>',
      rigaSpoiler(l, ['Si vedono solo i testi letti; gli altri sono contati.', 'Si vedono solo i testi letti; gli altri sono contati per tipo.',
        'Si vedono anche i testi non ancora letti, spenti e segnati.'])]));
    html.push(senzaPartita());
    if (P && P.tabelle && !P.tabelle.cubo && !P.tabelle.telemetria) {
      html.push('<p class="nota-grigia">Questa cronaca non registra ancora le letture (serve il registro degli eventi della ScummVM italiana).</p>');
    }
    collezioni(q, l, indice, html);
    // i gruppi: per luogo (alfabetico, in fondo i doni e i testi senza luogo) o per tipo (nell'ordine di biblioteca.json)
    var gruppi = {}, ordineGruppi = [];
    visibili.forEach(function (k) {
      var v = B.testi[k];
      if (!cercato(q, [v.titolo, L[k] || '', v.luogo || ''])) return;
      var g = v.in_cima ? '!' + k : ordine === 'tipo' ? v.tipo : (v.dono ? '~dono' : (v.luogo || '~altrove'));
      if (!gruppi[g]) { gruppi[g] = []; ordineGruppi.push(g); }
      gruppi[g].push(k);
    });
    if (ordine === 'tipo') {
      var pos = {};
      (B.tipi || []).forEach(function (t, i) { pos[t.id] = i; });
      ordineGruppi.sort(function (a, b) { return (b.charAt(0) === '!') - (a.charAt(0) === '!') || (pos[a] || 0) - (pos[b] || 0); });
    } else ordineGruppi.sort(function (a, b) {   // il Codex in cima, i doni e i testi senza luogo in fondo
      return (b.charAt(0) === '!') - (a.charAt(0) === '!') || (a.charAt(0) === '~') - (b.charAt(0) === '~') || a.localeCompare(b, 'it');
    });
    ordineGruppi.forEach(function (g) {
      var nome = g.charAt(0) === '!' ? 'Il Codex della Saggezza Suprema' : ordine === 'tipo' ? tipoDi(g).nome : g === '~dono' ? 'Ricevuti da qualcuno' : g === '~altrove' ? 'Per le strade di Britannia' : g;
      var id = idSicuro('testi-' + g);
      var lista = gruppi[g];
      var n = lista.filter(function (k) { return letto(k); }).length;
      indice.push('<li><a href="#' + id + '">' + esc(nome) + '</a> <small class="libretto">(' + (l === 2 ? n + '/' + lista.length : n) + ')</small></li>');
      html.push('<section class="gruppo-testi"><h2 id="' + id + '">' + esc(nome) + '</h2><ol class="scaffale">' +
        lista.map(function (k) { return voceTesto(k); }).join('') + '</ol></section>');
    });
    if (!ordineGruppi.length) {
      html.push('<p class="vuoto">' + (q ? 'Nessun testo per questa ricerca.' : P && P.partita ? 'Nessun testo letto, per ora: cercate i libri nelle biblioteche e nelle case, le insegne nelle città, le lapidi nei cimiteri.' : 'Nessun testo letto.') + '</p>');
    }
    // i non letti, contati (con «Prudente» per tipo)
    var mancano = tutti.length - letti.length;
    if (l < 2 && mancano && P && P.partita) {
      if (l === 1) {
        var perTipo = {};
        tutti.forEach(function (k) { if (!letto(k)) perTipo[B.testi[k].tipo] = (perTipo[B.testi[k].tipo] || 0) + 1; });
        html.push('<p class="nota-grigia">Restano da leggere: ' + (B.tipi || []).filter(function (t) { return perTipo[t.id]; }).map(function (t) {
          return perTipo[t.id] + ' ' + (perTipo[t.id] === 1 ? t.uno : t.nome.toLowerCase());
        }).join(', ') + '.</p>');
      } else html.push('<p class="nota-grigia">' + (mancano === 1 ? 'Resta un testo da leggere' : 'Restano ' + mancano + ' testi da leggere') + ' nel mondo.</p>');
    }
  }
  // le collezioni: una carta ciascuna, una casella per pezzo nell'ordine in cui stanno nel mondo
  function collezioni(q, l, indice, html) {
    if (q || !(P && P.partita || l === 2)) return;
    var nasc = 0, carte = (B.collezioni || []).filter(function (c) {
      var cominciata = c.testi.some(function (k) { return letto(String(k)); });
      if (!cominciata && l === 0) { nasc++; return false; }
      return true;
    }).map(function (c) {
      var n = c.testi.filter(function (k) { return letto(String(k)); }).length, tot = c.testi.length;
      return '<li class="collezione' + (n === tot ? ' completa' : '') + '" data-collezione="' + esc(c.id) + '"><h3>' + esc(c.titolo) + '</h3>' +
        '<p class="nota-grigia">' + esc(c.sotto) + '</p>' +
        '<p class="conto-collezione"><strong>' + n + '</strong> ' + esc(n === 1 ? c.uno : c.tanti) + ' su ' + tot + (n === tot ? ' · completa' : '') + '</p>' +
        '<ul class="caselle">' + c.testi.map(function (k) {
          var v = B.testi[k] || {}, r = letto(String(k)), nome = U6.maiuscola(String(v.titolo || '').toLowerCase());
          if (!v.runico) nome = v.titolo || '';
          if (r) return '<li><a class="casella" href="#t' + k + '" data-apri-testo="' + k + '" title="' + esc(nome) + '">' + U6.tesseraHtml(c.tessera, 1, nome) + '</a></li>';
          var manca = l === 2 ? nome + (v.luogo ? ' (' + v.luogo + ')' : '') + ': non ancora ' + (c.uno === 'libro' ? 'letto' : 'visto') : c.uno + ' da trovare';
          return '<li><span class="casella vuota" role="img" aria-label="' + esc(manca) + '" title="' + esc(U6.maiuscola(manca)) + '">' + U6.tesseraHtml(c.tessera) + '</span></li>';
        }).join('') + '</ul></li>';
    });
    if (!carte.length && !nasc) return;
    indice.push('<li><a href="#b-collezioni">Le collezioni</a></li>');
    html.push('<section class="sezione-collezioni"><h2 id="b-collezioni">Le collezioni</h2>' +
      (carte.length ? '<ul class="collezioni">' + carte.join('') + '</ul>' : '') +
      (nasc ? '<p class="nota-grigia">' + (nasc === 1 ? 'Un\'altra collezione comincia' : (carte.length ? 'Altre ' : '') + nasc + ' collezioni cominciano') + ' col primo pezzo che trovate.</p>' : '') + '</section>');
  }
  function voceTesto(k, aggiunta) {
    var v = B.testi[k], t = tipoDi(v.tipo), r = letto(k);
    var meta = r ? 'letto ' + volte(r.n) + (r.prima ? ', la prima: ' + quando(r.prima) : '') : 'non ancora letto';
    var dove = ordine === 'tipo' ? (v.dono ? 'ricevuto da qualcuno' : v.luogo || '') : t.uno;
    var copie = v.copie ? ' · ' + v.copie + ' copie nel mondo' : '';
    return '<li class="testo' + (r ? '' : ' non-letto') + '" data-testo="' + esc(k) + '"><details data-id="t' + esc(k) + '"><summary>' +
      '<span class="icona-testo" aria-hidden="true">' + U6.tesseraHtml(t.tessera, 0.5) + '</span>' +
      '<span class="titolo-testo">' + titoloDi(v) + '</span>' +
      '<span class="meta-testo">' + esc([dove, meta].filter(Boolean).join(' · ') + copie) + '</span></summary>' +
      '<div class="testo-libro">' + testoLibro(L[k] || '') + '</div></details>' + (aggiunta || '') + '</li>';
  }

  // --- Taccuino dei mantra ---------------------------------------------------------------------------------------
  function fonteDi(id) {
    var s = sentita(id);
    if (!s || !s.prima) return '';
    return '<p class="fonte">Ve l\'ha detto <strong>' + esc(s.prima.nome) + '</strong>' + (s.nota ? ' (' + esc(s.nota) + ')' : '') +
      (s.volte > 1 ? ', ' + volte(s.volte) : '') + '<span class="quando"> · ' + esc(quando(s.prima)) + '</span></p>' +
      (s.righe && s.righe.length ? '<blockquote>' + s.righe.map(function (r) { return esc(r.trim()); }).join('<br>') + '</blockquote>' : '');
  }
  function libriLetti(v) { return (v.libri || []).filter(function (k) { return letto(String(k)); }); }
  function nomiInsegnanti(v) {
    var nomi = (v.fonti || []).map(function (f) { return nomiPng[f.npc] || ('personaggio ' + f.npc); });
    (v.libri || []).forEach(function (k) { if (B.testi[k]) nomi.push(B.testi[k].titolo); });
    return nomi;
  }
  function taccuino(q, l, indice, html) {
    var T = B.taccuino || {}, nascosteTot = 0;
    html.push(intestazione('Taccuino dei mantra', 878, [
      '<p class="nota-grigia">Le parole sacre che avete sentito o letto in Britannia: i mantra delle otto virtù, le sillabe dei principi gargoyle, la lingua dei gargoyle. Ogni voce dice chi ve l\'ha insegnata.</p>',
      rigaSpoiler(l, ['Si vede solo ciò che avete sentito o letto.', 'Si vede solo ciò che avete sentito o letto.',
        'Si vede anche ciò che non avete ancora sentito, spento, con chi lo insegna.'])]));
    html.push(senzaPartita());
    // i mantra
    var meditati = (P && P.meditati) || [], campi = (P && P.campi) || [];
    var carte = (T.mantra || []).map(function (v) {
      var sent = sentita(v.id), libri = libriLetti(v);
      var pronunciato = meditati.indexOf(v.altare) >= 0, dissolto = campi.indexOf(v.runa) >= 0;
      var noto = !!(sent || libri.length || pronunciato || dissolto);
      if (!cercato(q, [v.virtu, noto || l === 2 ? v.mantra : ''].concat(sent ? sent.righe : []))) return '';
      var segni = [];
      if (dissolto) segni.push('avete dissolto il campo del santuario');
      if (pronunciato) segni.push('avete meditato all\'altare');
      var corpo = '';
      if (sent) corpo += fonteDi(v.id);
      libri.forEach(function (k) {
        corpo += '<p class="fonte">L\'avete letto in <strong>' + esc(B.testi[k].titolo) + '</strong><span class="quando"> · ' + esc(quando(letto(String(k)).prima)) + '</span></p>';
      });
      if (segni.length) corpo += '<p class="fonte">' + esc(U6.maiuscola(segni.join(' e '))) + '.</p>';
      if (!noto) corpo = l === 2 ? '<p class="fonte spento">Non ancora sentito. Lo insegna: ' + esc(nomiInsegnanti(v).join(', ')) + '.</p>' : '<p class="fonte spento">Non l\'avete ancora sentito.</p>';
      return '<li class="carta-mantra' + (noto ? '' : ' non-noto') + '"><span class="runa-mantra">' + U6.tesseraHtml(v.tessera, 1, 'Runa ' + (/^[AEIOUÀ-Ü]/.test(v.virtu) ? 'dell\'' : 'della ') + v.virtu) + '</span>' +
        '<div><h3>' + esc(v.virtu) + '</h3><p class="mantra">' + (noto || l === 2 ? scritta(v.mantra.toUpperCase(), 'grande') + ' <span class="in-chiaro">«' + esc(v.mantra) + '»</span>' : '<span class="in-chiaro">???</span>') + '</p>' + corpo + '</div></li>';
    }).join('');
    indice.push('<li><a href="#b-mantra">I mantra delle virtù</a></li>');
    html.push('<section class="sezione-taccuino"><h2 id="b-mantra">I mantra delle virtù</h2>' +
      '<p class="nota-grigia">Si pronunciano usando la runa accanto al campo di forza di un santuario, e all\'altare per meditare.</p>' +
      (carte ? '<ul class="mantra-griglia">' + carte + '</ul>' : '<p class="vuoto">Nessun mantra per questa ricerca.</p>') + '</section>');

    // le sillabe dei tre principi
    var sillabe = (T.sillabe || []).filter(function (v) { return sentita(v.id) || l === 2; });
    nascosteTot += (T.sillabe || []).length - sillabe.length;
    if (sillabe.length) {
      var tutte = (T.sillabe || []).every(function (v) { return sentita(v.id); });
      var sing = T.singolarita && (P && P.singolarita || l === 2);
      indice.push('<li><a href="#b-sillabe">Le sillabe dei principi</a></li>');
      html.push('<section class="sezione-taccuino"><h2 id="b-sillabe">Le sillabe dei principi</h2><ul class="voci-taccuino">' +
        sillabe.map(function (v) {
          var s = sentita(v.id);
          return '<li class="' + (s ? '' : 'non-noto') + '"><h3>' + esc(v.principio) + ': ' + scritta(v.sillaba.toLowerCase()) + ' <span class="in-chiaro">«' + esc(v.sillaba) + '»</span></h3>' +
            (s ? fonteDi(v.id) : '<p class="fonte spento">Non ancora sentita. La dice: ' + esc(nomiInsegnanti(v).join(', ')) + '.</p>') + '</li>';
        }).join('') + '</ul>' +
        (sing ? '<p class="singolarita">Insieme sono il Mantra della Singolarità: ' + scritta(T.singolarita.mantra.toLowerCase(), 'grande') + ' <span class="in-chiaro">«' + esc(T.singolarita.mantra) + '»</span>' +
          (P && P.singolarita ? ', che avete pronunciato all\'Altare della Singolarità.' : '.') + '</p>'
          : tutte ? '<p class="nota-grigia">Tre sillabe, tre principi: che cosa diranno, messe insieme?</p>' : '') + '</section>');
    }

    // le parole gargoyle: dalle scritte lette e dai personaggi
    var parole = [];
    (T.parole_scritte || []).forEach(function (p, i) {
      var r = letto(String(p.testo));
      if (r || l === 2) parole.push({ id: 'ps' + i, gargoyle: p.gargoyle, traduzione: p.traduzione, nota: r ? 'letta su: ' + B.testi[p.testo].titolo + (r.prima && r.prima.luogo ? ' (' + r.prima.luogo + ')' : '') : 'si legge su: ' + B.testi[p.testo].titolo, noto: !!r });
      else nascosteTot++;
    });
    (T.parole || []).forEach(function (p) {
      var s = sentita(p.id);
      if (s || l === 2) parole.push({ id: p.id, gargoyle: p.gargoyle, traduzione: p.traduzione, dettaPer: p.id, noto: !!s, insegnanti: nomiInsegnanti(p) });
      else nascosteTot++;
    });
    // una parola sola per scritta (la stessa insegna sta in piu' posti)
    var viste = {};
    parole = parole.filter(function (p) { var k = piano(p.gargoyle); if (viste[k]) return false; viste[k] = true; return cercato(q, [p.gargoyle, p.traduzione]); });
    if (parole.length) {
      parole.sort(function (a, b) { return a.gargoyle.localeCompare(b.gargoyle, 'it'); });
      indice.push('<li><a href="#b-parole">Parole gargoyle</a> <small class="libretto">(' + parole.filter(function (p) { return p.noto; }).length + ')</small></li>');
      html.push('<section class="sezione-taccuino"><h2 id="b-parole">Parole gargoyle</h2>' +
        '<p class="nota-grigia">Le scritte gargoyle con la loro traduzione, come le mostra il gioco, e le parole che qualcuno vi ha tradotto.</p><dl class="glossario">' +
        parole.map(function (p) {
          return '<div class="' + (p.noto ? '' : 'non-noto') + '"><dt>' + scritta(p.gargoyle.toLowerCase()) + ' <span class="in-chiaro">' + esc(p.gargoyle) + '</span></dt><dd>«' + esc(p.traduzione) + '»' +
            (p.dettaPer ? (p.noto ? fonteDi(p.dettaPer) : '<p class="fonte spento">Non ancora sentita. La dice: ' + esc(p.insegnanti.join(', ')) + '.</p>') : '<span class="fonte-breve">' + esc(p.nota) + '</span>') + '</dd></div>';
        }).join('') + '</dl></section>');
    }

    // le burle
    var burle = (T.burle || []).filter(function (v) {
      var nota = sentita(v.id) || libriLetti(v).length;
      if (!nota && l < 2) { nascosteTot++; return false; }
      return cercato(q, [v.parola, v.spiega]);
    });
    if (burle.length) {
      indice.push('<li><a href="#b-burle">Mantra falsi e burle</a></li>');
      html.push('<section class="sezione-taccuino"><h2 id="b-burle">Mantra falsi e burle</h2><p class="nota-grigia">Da non pronunciare ai santuari.</p><ul class="voci-taccuino">' +
        burle.map(function (v) {
          var s = sentita(v.id), libri = libriLetti(v), noto = !!(s || libri.length);
          return '<li class="' + (noto ? '' : 'non-noto') + '"><h3>«' + esc(v.parola) + '»</h3><p>' + esc(U6.maiuscola(v.spiega)) + '.</p>' +
            (s ? fonteDi(v.id) : '') + libri.map(function (k) {
              return '<p class="fonte">L\'avete letto in <strong>' + esc(B.testi[k].titolo) + '</strong>.</p>';
            }).join('') + (noto ? '' : '<p class="fonte spento">Non ancora ' + (v.libri ? 'letto' : 'sentito') + '.</p>') + '</li>';
        }).join('') + '</ul></section>');
    }
    if (l < 2) html.push(nascoste(nascosteTot, ['voce del taccuino', 'voci del taccuino']));
  }

  // --- Canzoniere ---------------------------------------------------------------------------------------------
  function canzoniere(q, l, indice, html) {
    html.push(intestazione('Canzoniere', 697, [
      '<p class="nota-grigia">Le canzoni e le rime che i personaggi vi hanno cantato, con le parole che avete sentito; gli strumenti che avete suonato; le strofe del bardo della compagnia al bivacco.</p>',
      rigaSpoiler(l, ['Si vedono solo le canzoni sentite; le altre sono contate.', 'Si vedono solo le canzoni sentite; le altre sono contate.',
        'Si vedono anche le canzoni non ancora sentite, col titolo e chi le canta.'])]));
    html.push(senzaPartita());
    // le canzoni
    var nasc = 0;
    var voci = (B.canzoni || []).filter(function (c) {
      var s = sentita(c.id) || (c.pietre && P && P.pietre > 0);
      if (!s && l < 2) { nasc++; return false; }
      return cercato(q, [c.titolo, nomiPng[c.npc] || '', c.luogo || ''].concat(sentita(c.id) ? sentita(c.id).righe : []));
    });
    indice.push('<li><a href="#b-canzoni">Canzoni e rime</a> <small class="libretto">(' + (B.canzoni || []).filter(function (c) { return sentita(c.id); }).length + ')</small></li>');
    html.push('<section class="sezione-canzoni"><h2 id="b-canzoni">Canzoni e rime</h2>' + (voci.length ? '<ul class="canzoni">' + voci.map(voceCanzone).join('') + '</ul>' :
      '<p class="vuoto">' + (q ? 'Nessuna canzone per questa ricerca.' : 'Nessuna canzone sentita, per ora: nelle taverne i bardi cantano volentieri, se glielo chiedete.') + '</p>') +
      (l < 2 ? nascoste(nasc, ['canzone', 'canzoni']) : '') + '</section>');
    // gli strumenti
    indice.push('<li><a href="#b-strumenti">Gli strumenti suonati</a></li>');
    var suonati = (P && P.strumenti) || [], perObj = {};
    (B.strumenti || []).forEach(function (s) { perObj[s.obj] = s; });
    html.push('<section class="sezione-canzoni"><h2 id="b-strumenti">Gli strumenti suonati</h2>' + (suonati.length ? '<ul class="strumenti">' + suonati.map(function (s) {
      var d = perObj[s.obj] || {};
      return '<li>' + (d.tessera ? U6.tesseraHtml(d.tessera) : '') + '<span><strong>' + esc(U6.maiuscola(d.nome || nomeOggetto(s.obj))) + '</strong> · ' + esc(volte(s.n)) + '</span></li>';
    }).join('') + '</ul>' + (P.note ? '<p class="nota-grigia">In tutto ' + esc(conta(P.note, 'nota', 'note')) + ' suonate coi tasti da 0 a 9.</p>' : '') :
      '<p class="vuoto">Non avete ancora suonato nessuno strumento: usatene uno e premete i tasti da 0 a 9.</p>') + '</section>');
    // le strofe del bardo
    var strofe = ((P && P.strofe) || []).filter(function (s) { return cercato(q, s.versi.concat([s.cantore])); });
    indice.push('<li><a href="#b-strofe">Le strofe del bivacco</a> <small class="libretto">(' + ((P && P.strofe) || []).length + ')</small></li>');
    html.push('<section class="sezione-canzoni"><h2 id="b-strofe">Le strofe del bivacco</h2>' +
      '<p class="nota-grigia">Quando la compagnia si corica, il bardo (Iolo, Gwenno o Leodon) canta le vostre ultime imprese: con la comodità «Canto del bardo» le parole sono queste.</p>' +
      (strofe.length ? '<ol class="strofe">' + strofe.map(function (s) {
        return '<li><p class="versi">' + s.versi.map(esc).join('<br>') + '</p><p class="fonte">' + esc(s.cantore) + '<span class="quando"> · ' + esc(quando(s)) + '</span></p></li>';
      }).join('') + '</ol>' : '<p class="vuoto">' + (q ? 'Nessuna strofa per questa ricerca.' : 'Nessuna strofa, per ora: il bardo canta al bivacco, dopo un\'impresa.') + '</p>') + '</section>');
  }
  function voceCanzone(c) {
    var s = sentita(c.id), nome = nomiPng[c.npc] || ('personaggio ' + c.npc);
    var h = '<li class="canzone' + (s || (c.pietre && P && P.pietre) ? '' : ' non-noto') + '"><h3>' + esc(c.titolo) + '</h3>';
    if (s) {
      h += '<p class="fonte">' + (c.melodia ? 'L\'ha suonata' : c.pietre ? 'Ve l\'ha insegnata' : 'L\'ha cantata') + ' <strong>' + esc(s.prima.nome) + '</strong>' + (s.volte > 1 ? ', ' + volte(s.volte) : '') +
        '<span class="quando"> · ' + esc(quando(s.prima)) + '</span></p>';
      h += '<blockquote class="versi">' + s.righe.map(function (r) { return esc(r.replace(/^\s+|\s+$/g, '')).replace(/\n+/g, '<br>'); }).join('<br>') + '</blockquote>';
    } else if (!c.pietre) h += '<p class="fonte spento">Non ancora sentita. La canta ' + esc(nome) + (c.luogo ? ', a ' + esc(c.luogo) : '') + '.</p>';
    if (c.pietre) {
      h += '<p class="note-pietre">Sui tasti dello strumento: <span class="pergamena">' + esc(B.pietre || '') + '</span></p>';
      h += '<p class="fonte">' + (P && P.pietre ? 'L\'avete suonata fino in fondo ' + esc(volte(P.pietre)) + '.' : 'Non l\'avete ancora suonata fino in fondo.') + '</p>';
      if (!s && l2()) h += '<p class="fonte spento">La insegna ' + esc(nome) + (c.luogo ? ', a ' + esc(c.luogo) : '') + '.</p>';
    }
    return h + '</li>';
  }
  // --- Cronologia di Britannia -------------------------------------------------------------------------------------
  // le note sulla saga: mai in mezzo alle parole del gioco, chiuse, con il gioco e l'anno sulla linguetta
  function notaSaga(n, id) {
    return n ? '<details class="nota-saga" data-id="n' + esc(id) + '"><summary>Nella saga: ' + esc(n.gioco) + ' (' + esc(n.anno) + ')</summary><p>' + esc(n.testo) + '</p></details>' : '';
  }
  function cronologia(q, l, indice, html) {
    var C = P && P.cronologia, ere = C && C.ere || [];
    html.push(intestazione('Cronologia di Britannia', 861, [
      '<p class="nota-grigia">Le ere del mondo, dalla più lontana: i libri che le raccontano e le voci di chi se le ricorda. Ogni cosa compare qui dopo che l\'avete letta o sentita in gioco.</p>',
      rigaSpoiler(l, ['Si vede solo ciò che avete letto o sentito, senza le note sulla saga.', 'Si vede solo ciò che avete letto o sentito; le note sulla saga stanno chiuse.',
        'Si vedono anche le ere e le voci non ancora trovate, spente; delle voci si dice chi le racconta, non le parole.'])]));
    html.push(senzaPartita());
    if (guasto && !C) return;
    var viste = 0;
    ere.forEach(function (e) {
      // la risposta puo' essere di un livello piu' alto di quello appena scelto: qui non passa comunque niente di troppo
      var testi = e.testi.filter(function (k) { return l === 2 || letto(String(k)); });
      var voci = e.voci.filter(function (v) { return l === 2 || v.volte; });
      var nota = l ? e.nota : null, note = l ? e.note_testi || {} : {};
      if (!testi.length && !voci.length) return;
      if (q) {
        var tutta = cercato(q, [e.titolo]);
        testi = testi.filter(function (k) { return tutta || cercato(q, [B.testi[k].titolo, letto(String(k)) || l === 2 ? L[k] || '' : '']); });
        voci = voci.filter(function (v) { return tutta || cercato(q, [v.nome].concat(v.righe)); });
        if (!testi.length && !voci.length) return;
      }
      viste++;
      var trovate = testi.filter(function (k) { return letto(String(k)); }).length + voci.filter(function (v) { return v.volte; }).length;
      var id = idSicuro('era-' + e.id);
      indice.push('<li><a href="#' + id + '">' + esc(e.titolo) + '</a> <small class="libretto">(' + trovate + ')</small></li>');
      html.push('<section class="era' + (trovate ? '' : ' non-noto') + '" data-era="' + esc(e.id) + '"><h2 id="' + id + '">' + esc(e.titolo) + '</h2>' + notaSaga(nota, 'e-' + e.id) +
        (testi.length ? '<ol class="scaffale">' + testi.map(function (k) { return voceTesto(String(k), notaSaga(note[k], 't-' + k)); }).join('') + '</ol>' : '') +
        (voci.length ? '<ul class="voci-era">' + voci.map(function (v) {
          // sentita: il luogo e' quello della partita (quando); non sentita: dove sta chi la racconta
          var chi = '<strong>' + esc(v.nome) + '</strong>', dove = v.luogo ? ', ' + esc(v.luogo) : '';
          return '<li class="voce-era' + (v.volte ? '' : ' non-noto') + '" data-voce="' + esc(v.id) + '">' +
            (v.volte ? '<blockquote>' + v.righe.map(function (r) { return esc(r.trim()); }).join('<br>') + '</blockquote><p class="fonte">' + chi + (v.volte > 1 ? ', ' + volte(v.volte) : '') +
              '<span class="quando"> · ' + esc(quando(v.prima)) + '</span></p>' : '<p class="fonte spento">Non ancora sentita. Chi la racconta: ' + chi + dove + '.</p>') +
            notaSaga(l ? v.nota : null, 'v-' + v.id) + '</li>';
        }).join('') + '</ul>' : '') +
        (l === 1 && !q && e.mancano ? '<p class="nota-grigia">' + (e.mancano === 1 ? 'Qualcun altro, o un altro libro, ha ancora qualcosa da dirne.' : 'Di quest\'era restano ' + e.mancano + ' ricordi da trovare.') + '</p>' : '') + '</section>');
    });
    if (!viste) html.push('<p class="vuoto">' + (q ? 'Niente nella cronologia per questa ricerca.' : 'La cronologia è ancora bianca: cominciate dai libri del Lycaeum, o da chi è abbastanza vecchio da ricordare.') + '</p>');
    if (l < 2 && !q && C && P.partita) {
      if (C.nascoste.ere) html.push(nascoste(C.nascoste.ere, ['era', 'ere']));
      if (l === 0 && C.nascoste.note) html.push('<p class="nota-grigia">Le note sui legami con gli altri Ultima si vedono dallo spoiler «Prudente» in su.</p>');
    }
  }
  function l2() { return U6.spoiler() === 2; }
  var nomiPng = {}, nomiOggetti = {};
  function nomeOggetto(obj) { var n = nomiOggetti[obj]; return Array.isArray(n) ? n[0] : n || ('oggetto ' + obj); }

  // --- disegno --------------------------------------------------------------------------------------------------
  function segnaDorsi() {
    el('scelta-libro').querySelectorAll('[data-doc]').forEach(function (b) {
      var scelto = b.dataset.doc === documento;
      b.classList.toggle('attivo', scelto);
      b.setAttribute('aria-selected', scelto ? 'true' : 'false');
      b.tabIndex = scelto ? 0 : -1;
    });
    el('testo-biblioteca').setAttribute('aria-labelledby', 'dorso-' + documento);
    el('cerca-biblioteca').placeholder = SEGNAPOSTO[documento];
    el('ordine-testi').hidden = documento !== 'testi';
  }
  function disegna() {
    if (!B) return;
    var q = el('cerca-biblioteca').value.trim(), l = U6.spoiler(), indice = [], html = [];
    segnaDorsi();
    // i <details> aperti restano aperti quando la partita si rilegge
    var aperti = {};
    el('testo-biblioteca').querySelectorAll('details[open][data-id]').forEach(function (d) { aperti[d.dataset.id] = true; });
    if (documento === 'testi') testi(q, l, indice, html);
    else if (documento === 'taccuino') taccuino(q, l, indice, html);
    else if (documento === 'cronologia') cronologia(q, l, indice, html);
    else canzoniere(q, l, indice, html);
    el('voci-indice').innerHTML = indice.join('') || '<li class="vuoto">Nessuna voce.</li>';
    var t = el('testo-biblioteca');
    t.innerHTML = html.join('');
    t.querySelectorAll('details[data-id]').forEach(function (d) { if (aperti[d.dataset.id] || (q && documento === 'testi')) d.open = true; });
    t.setAttribute('aria-busy', 'false');
  }
  function scegli(doc) {
    documento = doc;
    U6.scrivi('biblioteca.doc', documento);
    disegna();
    var t = el('testo-biblioteca');
    t.scrollTop = 0;
    var pagina = t.closest('.pagina');
    if (pagina && t.getBoundingClientRect().top < pagina.getBoundingClientRect().top) t.scrollIntoView();
  }

  // --- dati ---------------------------------------------------------------------------------------------------
  function carica() {
    return U6.api('biblioteca', null, partitaChiesta ? { partita: partitaChiesta } : null).then(function (r) {
      if (!r || r.errore) throw new Error(r && r.errore || 'risposta vuota');
      guasto = false;
      var testo = JSON.stringify(r);
      if (testo === ultimaRisposta) return false;
      ultimaRisposta = testo;
      P = r;
      return true;
    }, function () { guasto = true; return true; }).catch(function () { guasto = true; return true; });
  }
  function nomi() {
    // i nomi dei personaggi (album) e degli oggetti: per le voci non ancora sentite e gli strumenti
    return Promise.all([U6.dati('album').catch(function () { return []; }), U6.dati('nomi_oggetti').catch(function () { return {}; })]).then(function (r) {
      (Array.isArray(r[0]) ? r[0] : []).forEach(function (a) { if (a && a.id && a.nome) nomiPng[a.id] = a.nome; });
      nomiOggetti = r[1] || {};
    });
  }

  el('scelta-libro').addEventListener('click', function (e) {
    var b = e.target.closest('[data-doc]');
    if (b) scegli(b.dataset.doc);
  });
  // i dorsi sono schede: frecce, Inizio e Fine scelgono il libro e ci portano il fuoco
  el('scelta-libro').addEventListener('keydown', function (e) {
    var dorsi = Array.prototype.slice.call(el('scelta-libro').querySelectorAll('[data-doc]'));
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
  el('cerca-biblioteca').addEventListener('input', disegna);
  el('ordine-testi').querySelectorAll('input[name="ordine"]').forEach(function (r) {
    r.checked = r.value === ordine;
    r.addEventListener('change', function () { if (this.checked) { ordine = this.value; U6.scrivi('biblioteca.ordine', ordine); disegna(); } });
  });
  // sul telefono l'indice si apre col pulsante
  el('apri-indice').addEventListener('click', function () {
    var aperto = el('indice-biblioteca').classList.toggle('indice-aperto');
    this.setAttribute('aria-expanded', aperto ? 'true' : 'false');
  });
  // cambiato lo spoiler si ridisegna subito con cio' che si ha; la Cronologia la compone il server col livello salvato,
  // che arriva poco dopo: la si richiede finche' non e' quella giusta (al piu' cinque volte)
  document.addEventListener('u6:spoiler', function () { disegna(); allineaCronologia(5); });
  function allineaCronologia(volte) {
    if (!volte || !P || !P.cronologia || P.cronologia.spoiler === U6.spoiler()) return;
    setTimeout(function () {
      carica().then(function (cambiata) { if (cambiata) disegna(); allineaCronologia(volte - 1); });
    }, 300);
  }
  // una casella piena di una collezione porta al suo testo, aperto
  el('testo-biblioteca').addEventListener('click', function (e) {
    var a = e.target.closest('[data-apri-testo]');
    if (!a) return;
    var d = el('testo-biblioteca').querySelector('details[data-id="t' + a.dataset.apriTesto + '"]');
    if (!d) return;
    e.preventDefault();
    d.open = true;
    d.scrollIntoView({ block: 'center' });
    d.querySelector('summary').focus({ preventScroll: true });
  });

  Promise.all([U6.dati('biblioteca'), U6.dati('libri'), nomi(), carica(), U6.spoilerPronto()]).then(function (r) {
    B = r[0] || {};
    L = r[1] || {};
    disegna();
    U6.giro(function () { return carica().then(function (cambiata) { if (cambiata) disegna(); }); }, GIRO);
  }, function () {
    el('testo-biblioteca').innerHTML = '<p class="avviso">I dati della biblioteca non si leggono (dati/biblioteca.json): ripubblicate il sito con mappa/pubblica.sh.</p>';
    el('testo-biblioteca').setAttribute('aria-busy', 'false');
  });
})();
