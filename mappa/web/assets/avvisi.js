/* Avvisi (PROGETTO_F5.md 6.2, proposta 25; F5.6B): su ogni pagina (inc/comune.php lo carica dopo cielo.js), un
   piccolo rotolo in basso a destra (.avvisi / .avviso di base.css) e, se lo si concede dal pulsante delle
   Preferenze, una notifica del browser, quando nel gioco CAMBIA qualcosa che conta:
     trono        Lord British siede sul trono mentre la compagnia e' al castello (la sua agenda, dati/personaggi.json,
                  id 5: sul trono a 307,348 dalle 8 alle 12 e dalle 14 alle 18; a mezzogiorno e alle 18 mangia, alle 19
                  siede altrove, alle 21 dorme). Al trono gli si chiede «cura» e guarisce la compagnia
                  (src/converse/A005_Lord_British.u6s:86 e 289-299; la parola italiana in traduzione/dialoghi.po)
     portale      i portali lunari portano alla meta scelta nelle Preferenze (una delle otto pietre), coi calcoli di
                  U6.Lune (assets/lune.js, caricato qui solo se c'e' una meta). Con lo spoiler «Nessuno» la meta e'
                  detta per fase della luna, come fa il pannello «Lune»
     riposo       il riposo torna a curare (provviste.riposo_fra_ore di api.php che arriva a 0)
     salute       un membro avvelenato, o con la salute bassa (sotto 10, il numero rosso del gioco, o sotto un quinto
                  della massima)
     salvataggio  l'ultimo punto salvato (salvataggio o caricamento nel registro: api.php, campo cronaca) ha piu' di
                  mezz'ora, a gioco acceso
     sessione     la sessione aperta compie due ore, poi ogni ora in piu'
     traguardi    onda 3 (sito.md proposta 2): un traguardo sbloccato o un passo di missione compiuto, appena il cronista
                  lo scrive (api.php, campo cronaca.novita: le ultime righe 'traguardo' e 'quest'); col collegamento alla
                  carta fra i Traguardi o alla riga del Diario. Sono cose fatte: niente da coprire a nessun livello di
                  spoiler; un passo chiuso da un'altra strada non si annuncia
   Mai un avviso d'eclissi (la lancia il giocatore). Ogni avviso nasce dal confronto fra due stati: il primo che la
   pagina vede e' solo il punto di partenza, quindi niente avvisi all'apertura; passando da una pagina all'altra
   nella stessa scheda il punto di partenza e' l'ultimo stato visto (sessionStorage, se e' di meno di 90 secondi fa).
   Gli stati arrivano dall'evento u6:vivo di cielo.js (ogni 20 s a pagina visibile); a pagina nascosta, con le
   notifiche accese, li chiede questo modulo ogni minuto. Uno stato col gioco spento (attivo falso) azzera il punto di
   partenza. Di serie: avvisi nella pagina accesi, notifiche spente (si accendono solo dal pulsante, che chiede il
   permesso al browser). Le scelte stanno in questo browser (U6.leggi/scrivi 'avvisi'); la voce delle Preferenze e'
   in inc/comune.php (fieldset #preferenze-avvisi) e la guida questo file. */
(function () {
  'use strict';

  var U6 = window.U6;
  if (!U6) return;
  var el = U6.el, esc = U6.esc;

  var TIPI = ['trono', 'portale', 'riposo', 'salute', 'salvataggio', 'sessione', 'traguardi'];
  var DI_SERIE = { pagina: true, notifiche: false, spenti: [], meta: null };
  // il recinto del fossato del castello di Lord British (genera_album.py, personaggi.js RECINTO)
  var CASTELLO = { x0: 281, y0: 336, x1: 333, y1: 391, z: 0 };
  // le ore in cui Lord British siede sul trono (la sua agenda in dati/personaggi.json, vedi sopra)
  var ORE_TRONO = [[8, 12], [14, 18]];
  var SOGLIA_SALVATAGGIO = 30 * 60;      // secondi
  var PRIMA_ORA_SESSIONE = 2;            // ore
  var SESSIONE_VECCHIA = 12;             // una sessione aperta da piu' ore e' rimasta aperta per sbaglio: non conta
  var FRESCO = 90 * 1000;                // il punto di partenza di un'altra pagina vale se e' di meno di 90 s fa
  var OGNI_NASCOSTA = 60 * 1000;         // a pagina nascosta, con le notifiche, uno stato al minuto
  var DURATA = 30 * 1000;                // un avviso resta nella pagina mezzo minuto (a pagina visibile)
  var MAX_AVVISI = 4;
  var DOPPIONE = 60 * 1000;              // la stessa notifica da due schede del sito: una sola, entro un minuto
  // le pietre lunari (lune.js: VIRTU, SANTUARI, la fase che vi porta e la sua descrizione per lo spoiler «Nessuno»)
  var SANTUARI = ["Santuario dell'Onestà", 'Santuario della Compassione', 'Santuario del Valore', 'Santuario della Giustizia',
    'Santuario del Sacrificio', "Santuario dell'Onore", 'Santuario della Spiritualità', "Santuario dell'Umiltà"];
  var CON_FASI = ['con la luna nuova', 'con la falce crescente', 'col primo quarto', 'con la gibbosa crescente',
    'con la luna piena', 'con la gibbosa calante', 'con l’ultimo quarto', 'con la falce calante'];
  function fasePietra(i) { return i === 0 ? 0 : 8 - i; }
  // «al Santuario del Valore», o con lo spoiler «Nessuno» «alla pietra lunare con la luna piena»
  function allaMeta(i) {
    return U6.spoiler() === 0 ? 'alla pietra lunare ' + CON_FASI[fasePietra(i)] : 'al ' + SANTUARI[i];
  }

  // --- le scelte ----------------------------------------------------------------------------------------------------
  function scelte() {
    var p = U6.leggi('avvisi', null) || {};
    var meta = typeof p.meta === 'number' && p.meta >= 0 && p.meta <= 7 ? Math.floor(p.meta) : null;
    return { pagina: p.pagina !== false, notifiche: p.notifiche === true,
      spenti: Array.isArray(p.spenti) ? p.spenti.filter(function (t) { return TIPI.indexOf(t) >= 0; }) : [], meta: meta };
  }
  function salva(nuove) {
    var p = scelte();
    Object.keys(nuove).forEach(function (k) { if (k in DI_SERIE) p[k] = nuove[k]; });
    U6.scrivi('avvisi', p);
    seguiNascosta();
    return p;
  }
  function acceso(tipo, p) { return p.spenti.indexOf(tipo) < 0; }
  function conNotifiche() { return typeof window.Notification === 'function'; }
  function notificheConcesse() { return conNotifiche() && Notification.permission === 'granted'; }

  // --- le condizioni di uno stato -----------------------------------------------------------------------------------
  // r: la risposta di api.php?azione=vivo. Ogni condizione vale undefined quando non si sa (un campo che manca): allora
  // non c'e' cambiamento possibile
  function ora(st) { var m = /^(\d{1,2})/.exec(st && st.ora || ''); return m ? +m[1] : null; }
  function alCastello(st) {
    return st && st.z === CASTELLO.z && st.x >= CASTELLO.x0 && st.x <= CASTELLO.x1 && st.y >= CASTELLO.y0 && st.y <= CASTELLO.y1;
  }
  function membri(r) {
    if (U6.Compagno && typeof U6.Compagno.membri === 'function') return U6.Compagno.membri(r);
    if (r.scheda && Array.isArray(r.scheda.membri)) return r.scheda.membri;
    return (Array.isArray(r.stato.compagnia) ? r.stato.compagnia : []).map(function (c) {
      return { n: c.n, nome: c.nome, pf: c.pf, pfmax: c.pfmax, stati: typeof c.stato === 'number' ? (c.stato & 1 ? ['avvelenato'] : []) : null };
    });
  }
  function istante(iso) { var t = Date.parse(iso || ''); return isNaN(t) ? null : t; }
  function condizioni(r, p) {
    var st = r.stato, c = {}, h = ora(st);
    c.trono = h === null || st.z == null ? undefined : !!alCastello(st) && ORE_TRONO.some(function (o) { return h >= o[0] && h < o[1]; });
    if (p.meta !== null && U6.Lune && typeof U6.Lune.stato === 'function') {
      var s = U6.Lune.stato(st.data, st.ora, st.pietre);
      c.portale = s ? !!(s.aperti && s.pietra === p.meta && s.dove) : undefined;
    }
    var rip = r.provviste ? r.provviste.riposo_fra_ore : null;
    c.riposo = typeof rip === 'number' ? rip === 0 : undefined;
    var male = [];
    membri(r).forEach(function (m) {
      if ((m.stati || []).indexOf('avvelenato') >= 0) male.push('v' + m.n);
      if (typeof m.pf === 'number' && m.pf > 0 && (m.pf < 10 || (typeof m.pfmax === 'number' && m.pf * 5 <= m.pfmax))) male.push('b' + m.n);
    });
    c.salute = male;
    var cr = r.cronaca, adesso = Date.now();
    var salvato = cr ? istante(cr.ultimo_salvataggio) : null, inizio = cr ? istante(cr.sessione_inizio) : null;
    c.salvataggio = salvato === null ? undefined : adesso - salvato >= SOGLIA_SALVATAGGIO * 1000;
    if (inizio !== null) {
      var ore = Math.floor((adesso - inizio) / 3600000);
      if (ore < SESSIONE_VECCHIA) c.sessione = { id: cr.sessione, ore: ore >= PRIMA_ORA_SESSIONE ? ore : 0 };
    }
    // le ultime righe di traguardi e missioni: l'id piu' alto, e le righe (al confronto si annunciano quelle piu' nuove)
    if (cr && Array.isArray(cr.novita)) {
      var voci = cr.novita.filter(function (v) { return v && typeof v.id === 'number'; });
      c.novita = { ultimo: voci.reduce(function (m, v) { return Math.max(m, v.id); }, 0), voci: voci };
    }
    return c;
  }
  // «Traguardo sbloccato: Le otto rune.» -> «Le otto rune»; «La Runa dell'Umilta': Hai indicato...» -> [missione, passo]
  function novita(prima, ora) {
    if (!prima || !ora || !(ora.ultimo > prima.ultimo)) return [];
    return ora.voci.filter(function (v) { return v.id > prima.ultimo; }).sort(function (a, b) { return a.id - b.id; }).map(function (v) {
      var t = String(v.testo || '').replace(/\s*\(già compiuto prima del diario\)/, '');
      if (v.tipo === 'traguardo') {
        return { tipo: 'traguardi', titolo: 'Traguardo sbloccato', testo: t.replace(/^Traguardo sbloccato:\s*/, '').replace(/\.$/, ''),
          href: 'traguardi.php#t=' + encodeURIComponent(String(v.rif || '')), collegamento: 'fra i Traguardi' };
      }
      if (v.tipo !== 'quest' || +v.escluso) return null;
      var i = t.indexOf(': ');
      return { tipo: 'traguardi', titolo: 'Passo compiuto' + (i > 0 ? ': ' + t.slice(0, i) : ''), testo: i > 0 ? t.slice(i + 2) : t,
        href: 'diario.php#evento=' + v.id, collegamento: 'nel Diario' };
    }).filter(Boolean);
  }

  // --- i cambiamenti --------------------------------------------------------------------------------------------------
  function nomeMembro(r, n) {
    var m = membri(r).filter(function (x) { return x.n === n; })[0];
    return m && m.nome ? m.nome : n === 1 ? 'L\'Avatar' : 'Un compagno';
  }
  function cambiamenti(prima, ora, r, p) {
    var avvisi = [];
    if (acceso('trono', p) && prima.trono === false && ora.trono === true) {
      avvisi.push({ tipo: 'trono', titolo: 'Lord British è sul trono',
        testo: 'Siete al castello: chiedetegli «cura» e guarirà tutta la compagnia.' });
    }
    if (acceso('portale', p) && p.meta !== null && prima.portale === false && ora.portale === true) {
      avvisi.push({ tipo: 'portale', titolo: 'I portali lunari portano alla meta',
        testo: 'Adesso un portale lunare vi porta ' + allaMeta(p.meta) + '.' });
    }
    if (acceso('riposo', p) && prima.riposo === false && ora.riposo === true) {
      avvisi.push({ tipo: 'riposo', titolo: 'Il riposo cura di nuovo', testo: 'Un bivacco adesso rimette in forze la compagnia.' });
    }
    if (acceso('salute', p) && Array.isArray(prima.salute) && Array.isArray(ora.salute)) {
      var nuovi = ora.salute.filter(function (k) { return prima.salute.indexOf(k) < 0; });
      var veleno = nuovi.filter(function (k) { return k.charAt(0) === 'v'; }).map(function (k) { return nomeMembro(r, +k.slice(1)); });
      var deboli = nuovi.filter(function (k) { return k.charAt(0) === 'b'; }).map(function (k) {
        var n = +k.slice(1), m = membri(r).filter(function (x) { return x.n === n; })[0];
        return nomeMembro(r, n) + (m ? ' (' + m.pf + (typeof m.pfmax === 'number' ? ' su ' + m.pfmax : '') + ')' : '');
      });
      if (veleno.length || deboli.length) {
        avvisi.push({ tipo: 'salute', titolo: veleno.length ? 'Veleno' + (deboli.length ? ' e salute bassa' : '') : 'Salute bassa',
          // «Veleno: Jaana.»: il nome prima del participio darebbe «Jaana è avvelenato» (onda 1, testi 13)
          testo: ((veleno.length ? 'Veleno: ' + elenco(veleno) + '. ' : '') +
            (deboli.length ? 'Salute bassa: ' + elenco(deboli) + '.' : '')).trim() });
      }
    }
    if (acceso('salvataggio', p) && prima.salvataggio === false && ora.salvataggio === true) {
      avvisi.push({ tipo: 'salvataggio', titolo: 'Da mezz\'ora non salvate',
        testo: 'L\'ultimo salvataggio è di più di trenta minuti fa: quello che avete fatto da allora non è al sicuro.' });
    }
    if (acceso('sessione', p) && prima.sessione && ora.sessione && prima.sessione.id === ora.sessione.id &&
        ora.sessione.ore > prima.sessione.ore && ora.sessione.ore >= PRIMA_ORA_SESSIONE) {
      avvisi.push({ tipo: 'sessione', titolo: 'Giocate da ' + ora.sessione.ore + ' ore',
        testo: 'Una pausa? Britannia vi aspetta dove l\'avete lasciata.' });
    }
    // al piu' tre per volta (un caricamento che porta molte righe insieme non riempie lo schermo)
    if (acceso('traguardi', p)) novita(prima.novita, ora.novita).slice(-3).forEach(function (a) { avvisi.push(a); });
    return avvisi;
  }
  function elenco(v) { return v.length > 1 ? v.slice(0, -1).join(', ') + ' e ' + v[v.length - 1] : v[0] || ''; }

  // --- il punto di partenza ---------------------------------------------------------------------------------------------
  // l'ultimo stato confrontato, anche fra le pagine della stessa scheda: {t, firma, c}; la firma e' la sessione del
  // gioco (o della cronaca) e la partita, cosi' un altro gioco non si confronta con questo
  var base = null;
  function firma(r) {
    return [r.stato.sessione || (r.cronaca && r.cronaca.sessione) || '', r.stato.nome || ''].join('|');
  }
  function leggiBase() {
    try {
      var b = JSON.parse(sessionStorage.getItem('u6mappa.avvisi.base') || 'null');
      return b && typeof b.t === 'number' && Date.now() - b.t < FRESCO && b.c ? b : null;
    } catch (e) { return null; }
  }
  function scriviBase(b) {
    try {
      if (b) sessionStorage.setItem('u6mappa.avvisi.base', JSON.stringify(b)); else sessionStorage.removeItem('u6mappa.avvisi.base');
    } catch (e) { /* niente */ }
  }

  // uno stato nuovo: si confronta col punto di partenza e diventa il punto di partenza
  function nuovoStato(r) {
    if (!r || !r.stato || r.riprova) return;
    var p = scelte();
    if (!r.attivo) { base = null; scriviBase(null); return; }
    if (!p.pagina && !(p.notifiche && notificheConcesse())) { base = null; return; }
    if (p.meta !== null && !U6.Lune) caricaLune();
    var c = condizioni(r, p), f = firma(r);
    if (!base) base = leggiBase();
    if (base && base.firma === f) cambiamenti(base.c, c, r, p).forEach(function (a) { avvisa(a, p); });
    base = { t: Date.now(), firma: f, c: c };
    scriviBase(base);
  }

  // --- nella pagina e nel browser ----------------------------------------------------------------------------------------
  function contenitore() {
    var c = el('avvisi');
    if (!c) {
      c = document.createElement('div');
      c.id = 'avvisi';
      c.className = 'avvisi';
      c.setAttribute('aria-live', 'polite');
      document.body.appendChild(c);
    }
    return c;
  }
  function avvisa(a, p) {
    if (p.pagina) nellaPagina(a);
    if (p.notifiche && notificheConcesse()) notifica(a);
  }
  function nellaPagina(a) {
    var c = contenitore(), d = document.createElement('div'), t = document.createElement('strong');
    d.className = 'avviso avviso-gioco';
    d.dataset.tipo = a.tipo;
    d.title = 'Un clic lo chiude';
    t.textContent = a.titolo;
    d.appendChild(t);
    d.appendChild(document.createElement('br'));
    d.appendChild(document.createTextNode(a.testo));
    if (a.href) {
      var l = document.createElement('a');
      l.href = a.href;
      l.textContent = a.collegamento || 'apri';
      d.appendChild(document.createTextNode(' · '));
      d.appendChild(l);
    }
    d.addEventListener('click', function (e) { if (!e.target.closest('a')) togli(d); });
    var vecchi = c.querySelectorAll('.avviso-gioco');
    for (var i = 0; i <= vecchi.length - MAX_AVVISI; i++) togli(vecchi[i]);
    c.appendChild(d);
    // il mezzo minuto conta a pagina visibile: un avviso arrivato mentre si guardava altrove aspetta chi torna
    var resta = DURATA, da = Date.now(), timer = 0;
    var parti = function () { clearTimeout(timer); da = Date.now(); timer = setTimeout(function () { togli(d); }, resta); };
    var ferma = function () { clearTimeout(timer); resta = Math.max(5000, resta - (Date.now() - da)); };
    d.__vista = function () { if (document.hidden) ferma(); else parti(); };
    document.addEventListener('visibilitychange', d.__vista);
    if (!document.hidden) parti();
  }
  function togli(d) {
    if (!d || !d.isConnected) return;
    if (d.__vista) document.removeEventListener('visibilitychange', d.__vista);
    d.classList.add('via');
    setTimeout(function () { d.remove(); }, 1000);
  }
  function notifica(a) {
    // due schede del sito vedono lo stesso cambiamento: la notifica la manda la prima
    // (per i traguardi la chiave e' la riga, non il tipo: due traguardi nello stesso minuto sono due notifiche)
    var inviati = U6.leggi('avvisi.inviati', {}) || {}, adesso = Date.now(), chiave = a.href || a.tipo;
    if (inviati[chiave] && adesso - inviati[chiave] < DOPPIONE) return;
    Object.keys(inviati).forEach(function (k) { if (adesso - inviati[k] >= DOPPIONE) delete inviati[k]; });
    inviati[chiave] = adesso;
    U6.scrivi('avvisi.inviati', inviati);
    try {
      var n = new Notification(a.titolo, { body: a.testo, tag: 'u6-' + (a.href || a.tipo), lang: 'it', icon: 'assets/icona.png' });
      n.onclick = function () { window.focus(); if (a.href) location.href = a.href; n.close(); };
    } catch (e) { /* un browser che vuole il service worker per le notifiche: restano quelle nella pagina */ }
  }

  // --- a pagina nascosta, con le notifiche: uno stato al minuto -----------------------------------------------------
  var timerNascosta = 0;
  function seguiNascosta() {
    clearInterval(timerNascosta);
    timerNascosta = 0;
    var p = scelte();
    if (!document.hidden || !p.notifiche || !notificheConcesse()) return;
    timerNascosta = setInterval(function () {
      if (!document.hidden) { seguiNascosta(); return; }
      U6.api('vivo').then(nuovoStato, function () { /* rete: al giro dopo */ });
    }, OGNI_NASCOSTA);
  }
  document.addEventListener('visibilitychange', seguiNascosta);

  // --- U6.Lune solo se serve (una meta scelta), dalla versione che la pagina porta nel fieldset delle Preferenze -----
  var luneInArrivo = false;
  function caricaLune() {
    if (U6.Lune || luneInArrivo) return;
    var f = el('preferenze-avvisi'), src = f && f.dataset.lune;
    if (!src || !/^assets\/lune\.js(\?v=\d+)?$/.test(src)) return;
    luneInArrivo = true;
    var s = document.createElement('script');
    s.src = src;
    s.onerror = function () { luneInArrivo = false; };
    document.body.appendChild(s);
  }

  // --- la voce delle Preferenze ---------------------------------------------------------------------------------------
  function riempiPreferenze() {
    var f = el('preferenze-avvisi');
    if (!f) return;
    var p = scelte();
    f.querySelector('[name="avvisi-pagina"]').checked = p.pagina;
    f.querySelectorAll('[name="avvisi-tipo"]').forEach(function (i) { i.checked = acceso(i.value, p); });
    var s = f.querySelector('[name="avvisi-meta"]');
    s.innerHTML = '<option value="">nessuna</option>' + SANTUARI.map(function (n, i) {
      var etichetta = U6.spoiler() === 0 ? 'La pietra ' + CON_FASI[fasePietra(i)] : n;
      return '<option value="' + i + '"' + (p.meta === i ? ' selected' : '') + '>' + esc(etichetta) + '</option>';
    }).join('');
    scriviNotifiche();
  }
  function esito(testo) { var e = el('esito-avvisi'); if (e) e.textContent = testo; }
  function scriviNotifiche(messaggio) {
    var b = el('avvisi-notifiche');
    if (!b) return;
    var p = scelte();
    if (!conNotifiche()) {
      b.disabled = true;
      b.textContent = 'Notifiche del browser';
      esito('Questo browser non ha le notifiche: restano gli avvisi nella pagina.');
      return;
    }
    var permesso = Notification.permission;
    b.disabled = permesso === 'denied';
    b.textContent = permesso === 'granted' && p.notifiche ? 'Spegni le notifiche del browser' :
      permesso === 'granted' ? 'Riaccendi le notifiche del browser' : 'Anche come notifiche del browser…';
    esito(messaggio || (permesso === 'denied' ? 'Il browser le ha negate a questo sito: si riattivano dalle impostazioni del sito nel ' +
      'browser.' : permesso === 'granted' && p.notifiche ? 'Notifiche accese: arrivano anche a pagina nascosta, finché il sito è aperto.' :
      'Notifiche spente.'));
  }
  function avviaPreferenze() {
    var f = el('preferenze-avvisi');
    if (!f) return;
    f.addEventListener('change', function (e) {
      var i = e.target;
      if (i.name === 'avvisi-pagina') salva({ pagina: i.checked });
      else if (i.name === 'avvisi-tipo') {
        var spenti = scelte().spenti.filter(function (t) { return t !== i.value; });
        if (!i.checked) spenti.push(i.value);
        salva({ spenti: spenti });
      } else if (i.name === 'avvisi-meta') {
        var m = i.value === '' ? null : +i.value;
        salva({ meta: m });
        // la meta nuova: niente avviso per lo stato di adesso, solo dal prossimo cambiamento
        base = null;
        scriviBase(null);
        if (m !== null) caricaLune();
      }
    });
    el('avvisi-notifiche').addEventListener('click', function () {
      if (!conNotifiche()) return;
      var p = scelte();
      if (Notification.permission === 'granted') {
        salva({ notifiche: !p.notifiche });
        scriviNotifiche();
        return;
      }
      // il permesso lo chiede solo questo pulsante, mai la pagina da sola. I browser di oggi rispondono con la promessa,
      // quelli di prima solo con la funzione: la risposta vale una volta
      var fatto = false, una = function (x) { if (!fatto) { fatto = true; risposta(x); } };
      var chiesta = Notification.requestPermission(una);
      if (chiesta && typeof chiesta.then === 'function') chiesta.then(una);
    });
    function risposta(x) {
      if (x === 'granted') {
        salva({ notifiche: true });
        scriviNotifiche('Notifiche accese: arrivano anche a pagina nascosta, finché il sito è aperto.');
        notifica({ tipo: 'prova', titolo: 'Notifiche accese', testo: 'Così arriveranno gli avvisi del gioco.' });
      } else scriviNotifiche(x === 'denied' ? 'Il browser non le ha concesse.' : 'Nessuna risposta: le notifiche restano spente.');
    }
    // il pannello si riempie quando si apre (lo apre comune.js, con lo stesso clic)
    document.addEventListener('click', function (e) { if (e.target.closest('[data-apri-preferenze]')) riempiPreferenze(); });
    document.addEventListener('u6:spoiler', riempiPreferenze);
    riempiPreferenze();
  }

  document.addEventListener('u6:vivo', function (e) { nuovoStato(e.detail); });
  function avvia() {
    avviaPreferenze();
    seguiNascosta();
    if (scelte().meta !== null) caricaLune();
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', avvia); else avvia();

  U6.Avvisi = { condizioni: condizioni, cambiamenti: cambiamenti, nuovoStato: nuovoStato, scelte: scelte };
}());
