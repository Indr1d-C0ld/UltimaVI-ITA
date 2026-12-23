/* La «Cronaca dell'Avatar» (cronaca_avatar.php; PROGETTO_F5.md 6, proposta 13): una pagina da stampare con la storia
   di una partita (o, con ?partita=0, della carriera): chi, quanto, le imprese, i traguardi, i primati, le battaglie,
   il bestiario e le righe salienti del diario. Gli stessi dati degli Annali (api.php: statistiche, conteggi, record,
   battaglie, cronaca_sintesi, cronaca), letti nella storia (D2a): cio' che resta dopo i caricamenti. Senza grafici, in
   tabelle e paragrafi, perche' si stampi bene anche in bianco e nero.
   Onesta' dei numeri, come negli Annali: il registro vale per partita (api.php registro_di()). Una partita giocata prima
   del registro ha i contatori del cronista e le stime della F5.2 (i nemici abbattuti stimati dall'esperienza, cadute e
   resurrezioni della memoria), e cio' che solo il registro conta e' «—»; nella carriera ai conteggi del registro si aggiungono i contatori delle partite
   giocate prima. Il piede della pagina lo dice. */
(function () {
  'use strict';
  var U6 = window.U6, el = U6.el, esc = U6.esc;
  var parametri = new URLSearchParams(location.search);
  var chiesta = parametri.has('partita') ? parseInt(parametri.get('partita'), 10) : null;
  var FASCE = ["Via dell'ombra", 'Cammino incerto', 'Viandante onesto', 'Sentiero della Virtù', 'Esemplare di Virtù'];
  var LIVELLI = ['in superficie', 'sotterranei, livello 1', 'sotterranei, livello 2', 'sotterranei, livello 3', 'sotterranei, livello 4',
    'Terra dei Gargoyle'];
  // le righe del diario che fanno la storia: le altre (arrivi, sessioni, oggetti) restano nel Diario
  var SALIENTI = { partita: 1, quest: 1, traguardo: 1, morte: 1, finale: 1, record: 1, livello_personaggio: 1, karma: 1, gargoyle: 1 };
  var ORDINE_LIBRO = {
    1: ['Create Food', 'Detect Magic', 'Detect Trap', 'Dispel Magic', 'Douse', 'Harm', 'Heal', 'Help', 'Ignite', 'Light'],
    2: ['Infravision', 'Magic Arrow', 'Poison', 'Reappear', 'Sleep', 'Telekinesis', 'Trap', 'Unlock Magic', 'Untrap', 'Vanish'],
    3: ['Curse', 'Dispel Field', 'Fireball', 'Great Light', 'Magic Lock', 'Mass Awaken', 'Mass Sleep', 'Peer', 'Protection', 'Repel Undead'],
    4: ['Animate', 'Conjure', 'Disable', 'Fire Field', 'Great Heal', 'Locate', 'Mass Dispel', 'Poison Field', 'Sleep Field', 'Wind Change'],
    5: ['Energy Field', 'Explosion', 'Insect Swarm', 'Invisibility', 'Lightning', 'Paralyze', 'Pickpocket', 'Reveal', 'Seance', 'X-ray'],
    6: ['Charm', 'Clone', 'Confuse', 'Flame Wind', 'Hail Storm', 'Mass Protect', 'Negate Magic', 'Poison Wind', 'Replicate', 'Web'],
    7: ['Chain Bolt', 'Enchant', 'Energy Wind', 'Fear', 'Gate Travel', 'Kill', 'Mass Curse', 'Mass Invisibility', 'Wing Strike', 'Wizard Eye'],
    8: ['Armageddon', 'Death Wind', 'Eclipse', 'Mass Charm', 'Mass Kill', 'Resurrect', 'Slime', 'Summon', 'Time Stop', 'Tremor']
  };
  // i primati come li scrive l'albo degli Annali: il titolo e l'unita' al singolare e al plurale ('s' un tempo reale,
  // 'min' minuti di gioco; l'esperienza e il livello vanno davanti al numero)
  var TITOLI_RECORD = {
    colpo_forte: ['Il colpo più forte', 'danno', 'danni'], spada_di_vetro: ['La spada di vetro', 'esperienza'], battaglia_lunga: ['La battaglia più lunga', 's'],
    strage: ['Strage', 'nemico', 'nemici'], nemico_temibile: ['Il nemico più temibile', 'esperienza'], mano_ferma: ['Mano ferma', 'colpo di fila', 'colpi di fila'],
    sul_filo: ['Sul filo della spada', 'punto ferita', 'punti ferita'], notte_di_magia: ['Notte di magia', 'incantesimo', 'incantesimi'],
    cerchio_alto: ['Il cerchio più alto', 'min'], grande_acquisto: ['Grande acquisto', 'moneta', 'monete'],
    cliente_affezionato: ['Cliente affezionato', 'moneta', 'monete'], forziere: ['Forziere pieno', 'moneta', 'monete'],
    gran_chiacchierone: ['Gran chiacchierone', 's'], giornata_incontri: ['Giornata di incontri', 'abitante', 'abitanti'],
    bibliotecario: ['Bibliotecario', 'testo', 'testi'], banchetto: ['Banchetto', 'pasto', 'pasti'], sbornia: ['Sbornia epica', 'livello'],
    hic: ['Hic! Hic! Hic!', '«Hic!»', '«Hic!»'], pesca_miracolosa: ['Pesca miracolosa', 'pesce', 'pesci'], tocco_leggero: ['Il tocco leggero', 'furto', 'furti'],
    maratona: ['Maratona', 's'], fedelta: ['Fedeltà', 'giorno di fila', 'giorni di fila'], instancabile: ['Instancabile', 'passo', 'passi'],
    esploratore_lampo: ['Esploratore lampo', 'luogo nuovo', 'luoghi nuovi'], traversata: ['La traversata più lunga', 'casella', 'caselle'],
    volo: ['Il volo più lungo', 'casella', 'caselle'], discesa_rapida: ['Discesa rapida', 's'], corsa_rune: ['Corsa alle rune', 's'],
    luce_costante: ['Luce costante', 'min'], risalita: ['Risalita', 'min']
  };

  function numero(n) { return typeof n === 'number' && isFinite(n) ? Math.round(n).toLocaleString('it-IT') : '—'; }
  // un numero con la parola al singolare o al plurale; '—' se il numero non c'e'
  function conta(n, uno, tanti) { return typeof n === 'number' && isFinite(n) ? numero(n) + ' ' + (Math.round(n) === 1 ? uno : tanti) : '—'; }
  function somma(o) { return Object.keys(o || {}).reduce(function (a, k) { return a + (+o[k] || 0); }, 0); }
  function durata(s) {
    s = Math.max(0, Math.round(+s || 0));
    if (s < 60) return s + ' s';
    var m = Math.floor(s / 60), h = Math.floor(m / 60);
    m %= 60;
    return h ? numero(h) + ' h' + (m ? ' ' + m + ' min' : '') : m + ' min';
  }
  function minuti(min) {
    min = Math.max(0, Math.round(+min || 0));
    var g = Math.floor(min / 1440), h = Math.floor(min % 1440 / 60);
    return g ? numero(g) + (g === 1 ? ' giorno' : ' giorni') + (h ? ' e ' + h + ' h' : '') : h + ' h ' + (min % 60) + ' min';
  }
  function giorno(iso) { var d = U6.dataReale(iso); return d ? d.split(',')[0] : ''; }
  function gioco(g) { return g ? U6.dataGioco.apply(null, String(g).split(' ')) : ''; }
  function fascia(k) { return FASCE[Math.max(0, Math.min(4, Math.floor(k / 20)))]; }
  function diCompagnia(k) { return /^\d+$/.test(k || ''); }
  function per(righe, chiave, campo) {
    var o = {};
    (righe || []).forEach(function (r) { o[r[chiave]] = (o[r[chiave]] || 0) + (+r[campo || 'n'] || 0); });
    return o;
  }
  function ordinate(o) { return Object.keys(o).sort(function (a, b) { return o[b] - o[a]; }); }
  // una tabella della scheda; sul telefono quelle larghe (le battaglie, la compagnia) scorrono di lato nel loro riquadro,
  // come le tabelle degli Annali, e non la pagina (in stampa il riquadro non taglia: statistiche.css)
  function tabella(intestazioni, righe, numeriche) {
    return '<div class="scorre-cronaca"><table class="tabella-scheda"><thead><tr>' + intestazioni.map(function (h, i) {
      return '<th scope="col"' + (numeriche && numeriche[i] ? ' class="numero"' : '') + '>' + esc(h) + '</th>';
    }).join('') + '</tr></thead><tbody>' + righe.map(function (r) {
      return '<tr>' + r.map(function (v, i) { return (i === 0 ? '<th scope="row">' : '<td' + (numeriche && numeriche[i] ? ' class="numero"' : '') + '>') + v + (i === 0 ? '</th>' : '</td>'); }).join('') + '</tr>';
    }).join('') + '</tbody></table></div>';
  }
  function sezione(titolo, corpo) { return corpo ? '<section class="sezione-cronaca"><h2>' + esc(titolo) + '</h2>' + corpo + '</section>' : ''; }
  function api(azione, p) {
    return U6.api(azione, null, p).then(function (d) { if (!d || d.errore) throw d || { errore: 'risposta vuota' }; return d; });
  }

  el('stampa').addEventListener('click', function () { window.print(); });

  var base = chiesta === null || isNaN(chiesta) ? {} : { partita: chiesta };
  api('statistiche', base).then(function (r) {
    var partita = r.partita, carriera = partita === 0, p = { partita: partita };
    var metriche = 'uccisioni,pacifici,incantesimi,danni_fatti,oro_speso,oro_ricevuto,dialoghi,letture,pasti,bevute,morti,cadute,resurrezioni';
    return Promise.all([r, api('conteggi', { partita: partita, metriche: metriche, lettura: 'storia' }).catch(function () { return { metriche: {} }; }),
      api('record', p).catch(function () { return {}; }), api('battaglie', { partita: partita, lettura: 'storia', limite: 2000 }).catch(function () { return { battaglie: [] }; }),
      carriera ? null : api('cronaca_sintesi', p).catch(function () { return null; }),
      carriera ? null : api('cronaca', { partita: partita, limite: 5000 }).catch(function () { return null; }),
      U6.dati('catalogo').catch(function () { return {}; }), U6.dati('traguardi_generali').catch(function () { return []; }),
      U6.dati('traguardi_nuovi').catch(function () { return []; }), U6.dati('nomi_oggetti').catch(function () { return {}; }),
      U6.dati('personaggi').catch(function () { return []; }), U6.dati('bestiario').catch(function () { return []; }),
      U6.dati('incantesimi').catch(function () { return {}; }),
      // onda 2: l'epilogo «Che ne e' stato di Britannia» (inc/api_epilogo.php), solo a finale visto
      carriera || !U6.Epilogo ? null : api('epilogo', p).catch(function () { return null; })]);
  }).then(function (t) {
    var r = t[0], c = t[1].metriche || {}, rec = t[2], bt = t[3].battaglie || [], sintesi = t[4], diario = t[5];
    var catalogo = t[6] || {}, nomiOgg = t[9] || {}, png = {}, specie = {}, inc = {};
    (t[10] || []).forEach(function (x) { if (x && x.id != null) png[x.id] = x.nome; });
    (t[11] || []).forEach(function (b) { if (b && b.obj != null) specie[b.obj] = b; });
    var perNome = {};
    ((t[12] || {}).incantesimi || []).forEach(function (s) { perNome[s.nome_en] = s.nome; });
    Object.keys(ORDINE_LIBRO).forEach(function (cc) { ORDINE_LIBRO[cc].forEach(function (en, i) { inc[(cc - 1) * 16 + i] = perNome[en] || en; }); });
    var carriera = r.partita === 0, avatar = r.avatar || 'l\'Avatar';
    var nomePng = function (n) { n = +n; return n === 1 ? avatar : n === 0 ? 'la nave' : png[n] || 'n. ' + n; };
    var nomeSpecie = function (o, plur) { var b = specie[o]; if (b) return plur ? b.nome_plurale || b.nome : b.nome; var x = nomiOgg[o]; return x ? x[plur ? 1 : 0] : 'n. ' + o; };
    var nomeOgg = function (o) { var x = nomiOgg[o]; return x ? x[0] : 'n. ' + o; };
    var st = r.stat || {}, s = r.sessioni || {};
    // il registro degli eventi (api.php registro_di()): da dove vengono i numeri
    var stato = (r.registro || {}).stato || 'assente', conCubo = !!(r.tabelle && r.tabelle.conteggi) && stato !== 'assente';
    // nella carriera, i contatori delle partite giocate prima del registro, da aggiungere al cubo
    var sr = carriera && conCubo && r.senza_registro && (r.senza_registro.partite || []).length ? r.senza_registro : null;
    var extra = function (k) { return !sr ? 0 : k === 'uccisioni_stimate' ? somma(sr.uccisioni_stimate) : +((sr.stat || {})[k]) || 0; };
    var stimato = function (rr) { return (rr || []).some(function (x) { return x.stima; }); };
    // il valore di una metrica che solo il registro conta: «—» senza registro
    var soloRegistro = function (metrica, n, f) {
      if (!conCubo) return '—';
      return f ? f(n) : numero(n);
    };
    var html = '';
    // l'intestazione
    var p = (r.partite || []).filter(function (x) { return +x.id === +r.partita; })[0] || {};
    var ritratti = r.impronta && r.impronta.ritratti || [];
    var ritratto = ritratti.length ? '<img class="ritratto" src="assets/u6/ritratti/avatar-' + ritratti[ritratti.length - 1] + '.png" width="56" height="64" alt="Ritratto di ' + esc(avatar) + '">' : '';
    document.title = 'Cronaca dell\'Avatar: ' + (carriera ? 'carriera' : avatar) + ' · Britannia';
    html += '<header class="testa-cronaca">' + ritratto + '<div><h1 id="titolo-cronaca">Cronaca ' + (carriera ? 'della carriera' : 'di ' + esc(avatar)) + '</h1>' +
      '<p class="sotto-cronaca">' + (carriera ? esc(conta((r.partite || []).length, 'partita', 'partite')) :
        (p.inizio ? 'Dal ' + esc(giorno(p.inizio)) : '') +
        (p.ultimo ? ' al ' + esc(giorno(p.ultimo)) : '')) + (r.aiuti && r.aiuti.si ? ' · con aiuti' : '') + '</p>' +
      '<p class="sotto-cronaca">' + esc(durata(s.secondi)) + ' di gioco in ' + esc(conta(s.numero || 0, 'sessione', 'sessioni')) + ' · ' +
      esc(conta(st.giorni, 'giorno', 'giorni')) + ' in Britannia' +
      (typeof r.karma === 'number' ? ' · karma ' + r.karma + ', ' + esc(fascia(r.karma)) : '') + '</p></div></header>';
    // in breve
    var uc = U6.senzaPacifici((c.uccisioni || []).filter(function (x) { return diCompagnia(x.k2); }), c.pacifici);
    var sommaN = function (rr, campo) { return (rr || []).reduce(function (a, x) { return a + (+x[campo || 'n'] || 0); }, 0); };
    var stimate = r.uccisioni_stimate || {}, conStime = typeof st.uccisioni_stimate === 'number' || Object.keys(stimate).length > 0;
    // i nemici abbattuti: dal cubo, piu' nella carriera quelli stimati
    // delle partite di prima del registro; senza registro, quelli stimati dall'esperienza (F5.2)
    var nemici;
    if (conCubo) {
      var piu = extra('uccisioni_stimate'), tutti = stimato(uc) && !uc.some(function (x) { return !x.stima; });
      nemici = numero(sommaN(uc) + piu) + (tutti && !piu ? ' (stimati)' : stimato(uc) || piu ? ' (in parte stimati)' : '');
    } else nemici = conStime ? numero(somma(stimate)) + ' (stimati)' : '—';
    var cadute = function (metrica, chiave) {
      if (!conCubo) return numero(st[chiave]);
      return numero(sommaN(c[metrica]) + extra(chiave)) + (stimato(c[metrica]) ? ' (stima)' : '');
    };
    var breve = [
      ['Luoghi visitati', numero(st.luoghi_visitati)], ['Città', numero(st.citta_visitate) + ' su 12'], ['Sotterranei', numero(st.dungeon_visitati) + ' su 7'],
      ['Abitanti conosciuti', numero(st.png_conosciuti)], ['Passi a piedi', numero(st.passi)],
      ['Nemici abbattuti', nemici], ['Incantesimi lanciati', soloRegistro('incantesimi', sommaN((c.incantesimi || []).filter(function (x) { return diCompagnia(x.k2); })))],
      ['Oro speso', soloRegistro('oro_speso', sommaN(c.oro_speso, 'somma'), function (n) { return conta(n, 'moneta', 'monete'); })],
      ['Oro ricevuto', soloRegistro('oro_ricevuto', sommaN(c.oro_ricevuto, 'somma'), function (n) { return conta(n, 'moneta', 'monete'); })],
      ['Conversazioni', soloRegistro('dialoghi', sommaN(c.dialoghi))], ['Letture', soloRegistro('letture', sommaN(c.letture))], ['Pasti', soloRegistro('pasti', sommaN(c.pasti))],
      ['Cadute dell\'Avatar', cadute('morti', 'morti')], ['Compagni caduti', cadute('cadute', 'compagni_caduti')], ['Resurrezioni', cadute('resurrezioni', 'resurrezioni')],
      // nella carriera, ogni traguardo una volta, con quelli di carriera (come il Codex e il confronto degli Annali)
      ['Traguardi', numero(carriera ? Object.keys((r.traguardi || []).concat(r.traguardi_carriera || []).reduce(function (o, k) { o[k] = 1; return o; }, {})).length :
        (r.traguardi || []).length)], ['Passi delle missioni', numero((r.passi || []).length)]
    ];
    html += sezione('In breve', '<dl class="breve-cronaca">' + breve.map(function (x) { return '<div><dt>' + esc(x[0]) + '</dt><dd class="numero">' + esc(x[1]) + '</dd></div>'; }).join('') + '</dl>');
    // la compagnia
    var membri = {};
    ['uccisioni', 'danni_fatti', 'incantesimi'].forEach(function (m) { (c[m] || []).forEach(function (x) { if (diCompagnia(x.k2) && x.k2 !== '0') membri[x.k2] = true; }); });
    var ids = Object.keys(membri).sort(function (a, b) { return +a - +b; });
    if (ids.length) {
      var u = per(uc, 'k2'), dfa = per((c.danni_fatti || []).filter(function (x) { return diCompagnia(x.k2); }), 'k2', 'somma');
      var ic = per((c.incantesimi || []).filter(function (x) { return diCompagnia(x.k2); }), 'k2');
      html += sezione('La compagnia', tabella(['Membro', 'Nemici abbattuti', 'Danni fatti', 'Incantesimi'], ids.map(function (k) {
        return [esc(nomePng(k)), numero(u[k] || 0) + (stimato(uc.filter(function (x) { return x.k2 === k; })) ? ' (stima)' : ''),
          numero(dfa[k] || 0), numero(ic[k] || 0)];
      }), [false, true, true, true]));
    }
    // il bestiario: le specie abbattute (dal cubo e, per le partite di prima del registro, stimate dall'esperienza)
    var sp = conCubo ? per(uc, 'k1') : {}, spStima = conCubo ? (sr ? sr.uccisioni_stimate || {} : {}) : stimate;
    Object.keys(spStima).forEach(function (k) { if (+spStima[k] > 0) sp[k] = (sp[k] || 0) + (+spStima[k]); });
    if (Object.keys(sp).length) {
      html += sezione('Il bestiario', '<p>' + ordinate(sp).map(function (k) { return numero(sp[k]) + ' ' + esc(nomeSpecie(+k, sp[k] !== 1)); }).join(', ') + '.</p>' +
        (Object.keys(spStima).some(function (k) { return +spStima[k] > 0; }) || stimato(uc) ? '<p class="nota-grigia">Stimati dall\'esperienza guadagnata' +
          (conCubo && uc.some(function (x) { return !x.stima; }) ? ' in parte' : '') + ': solo le specie il cui valore non si confonde con altre.</p>' : ''));
    }
    // le battaglie piu' dure: le cinque con piu' danni subiti
    if (bt.length) {
      var dure = bt.slice().sort(function (a, b) { return b.danni_subiti - a.danni_subiti || b.danni_fatti - a.danni_fatti; }).slice(0, 5);
      html += sezione('Le battaglie più dure', tabella(['Quando', 'Dove', 'Nemici', 'Danni subiti', 'Esito'], dure.map(function (b) {
        var nem = Object.keys(b.nemici || {}).map(function (k) { return b.nemici[k] + ' ' + nomeSpecie(+k, b.nemici[k] !== 1); }).join(', ');
        return [esc(giorno(b.reale_inizio)) + (b.gioco_inizio ? '<br>' + esc(gioco(b.gioco_inizio)) : ''), esc(b.luogo || LIVELLI[b.z] || ''), esc(nem),
          numero(b.danni_subiti), esc(b.esito || 'in corso') + (b.stima ? ' (stima)' : '')];
      }), [false, false, false, true, false]) + '<p class="nota-grigia">' + esc(conta(bt.length, 'battaglia', 'battaglie')) + ' in tutto' +
        (sr ? ', nelle partite col registro degli eventi' : '') + '.</p>');
    }
    // le imprese: le missioni compiute, con il passo che le ha chiuse
    var passi = {};
    ((sintesi && sintesi.passi) || []).forEach(function (x) { passi[x.quest + '/' + x.passo] = x; });
    var imprese = (catalogo.quest || []).map(function (q) {
      var fatti = q.passi.filter(function (x) { return passi[q.id + '/' + x.id]; });
      if (!fatti.length) return null;
      var ultimo = fatti.map(function (x) { return passi[q.id + '/' + x.id]; }).sort(function (a, b) { return String(b.reale).localeCompare(String(a.reale)); })[0];
      return [esc(q.titolo), fatti.length === q.passi.length ? 'compiuta' : esc(conta(fatti.length, 'passo', 'passi')) + ' su ' + numero(q.passi.length), esc(giorno(ultimo.reale)) + '<br>' + esc(gioco(ultimo.gioco))];
    }).filter(Boolean);
    if (imprese.length) html += sezione('Le imprese', tabella(['Missione', 'A che punto', 'L\'ultimo passo'], imprese));
    // i traguardi, in ordine di sblocco
    var titoli = {};
    (catalogo.traguardi || []).concat(t[7] || [], Array.isArray(t[8]) ? t[8] : (t[8] && t[8].traguardi) || []).forEach(function (x) { if (x && x.id) titoli[x.id] = x.titolo; });
    var presi = ((sintesi && sintesi.traguardi) || []).slice().sort(function (a, b) { return String(a.reale).localeCompare(String(b.reale)); });
    if (presi.length) {
      html += sezione('I traguardi', '<ol class="traguardi-cronaca">' + presi.map(function (x) {
        return '<li><span class="titolo-traguardo">' + esc(titoli[x.traguardo] || x.traguardo) + '</span> <span class="nota-grigia">' + esc(giorno(x.reale)) +
          (x.gioco ? ' · ' + esc(gioco(x.gioco)) : '') + (x.aiuti === 1 ? ' · con aiuti' : '') + (x.ereditato ? ' · già compiuto prima del diario' : '') + '</span></li>';
      }).join('') + '</ol>');
    }
    // i primati della partita (o di sempre, nella carriera)
    var lista = carriera ? rec.sempre : rec.partita;
    if ((lista || []).length) {
      html += sezione(carriera ? 'I record di sempre' : 'I record', tabella(['Record', 'Valore', 'Quando'], lista.filter(function (x) { return TITOLI_RECORD[x.record]; }).map(function (x) {
        var tr = TITOLI_RECORD[x.record];
        var v = tr[1] === 's' ? durata(x.valore) : tr[1] === 'min' ? minuti(x.valore) : !tr[2] ? tr[1] + ' ' + numero(x.valore) : conta(x.valore, tr[1], tr[2]);
        var d = x.dettaglio || {};
        var chi = d.chi && /^\d+$/.test(d.chi) ? nomePng(+d.chi) : (d.png != null ? nomePng(d.png) : '');
        var cosa = d.specie != null ? nomeSpecie(d.specie) : (d.contro != null ? 'contro ' + nomeSpecie(d.contro) : (d.obj != null ? nomeOgg(d.obj) : (d.inc != null ? inc[d.inc] : '')));
        return [esc(tr[0]), esc(v) + (chi || cosa ? '<br><span class="nota-grigia">' + esc([chi, cosa].filter(Boolean).join(', ')) + '</span>' : ''), esc(giorno(x.reale)) + (x.gioco ? '<br>' + esc(gioco(x.gioco)) : '')];
      })));
    }
    // onda 2: l'epilogo, a finale visto (assets/epilogo.js), prima del diario
    var ep = t[13];
    if (ep && ep.aperto && !ep.anteprima && ep.epilogo) html += sezione('Che ne è stato di Britannia', U6.Epilogo.html(ep.epilogo, { stampa: true }));
    // il diario, le righe salienti
    var righe = ((diario && diario.eventi) || []).filter(function (e) { return SALIENTI[e.tipo]; });
    if (righe.length) {
      html += sezione('Dal diario', '<ol class="diario-cronaca">' + righe.slice(-400).map(function (e) {
        return '<li><span class="quando-cronaca">' + esc(giorno(e.reale)) + (e.gioco ? ' · ' + esc(String(e.gioco).split(' ')[0]) : '') + '</span> ' + esc(e.testo) + '</li>';
      }).join('') + '</ol>' + (righe.length > 400 ? '<p class="nota-grigia">Le ultime 400 di ' + numero(righe.length) + ' righe salienti.</p>' : ''));
    }
    // il piede: da dove vengono i numeri
    var piede = ['I numeri sono quelli della storia: ciò che resta dopo i caricamenti.'];
    if (!(r.tabelle && r.tabelle.conteggi)) piede.push('La cronaca non ha ancora il registro degli eventi: i nemici abbattuti sono stimati dall\'esperienza, le cadute vengono dai contatori del cronista, e ciò che solo il registro conta è «—».');
    else if (!conCubo) piede.push((carriera ? 'Le partite sono state giocate' : 'La partita è stata giocata') + ' prima del registro degli eventi: i nemici abbattuti sono stimati ' +
      'dall\'esperienza, cadute e resurrezioni vengono dai contatori del cronista, e ciò che solo il registro conta (incantesimi, oro, conversazioni, letture, pasti) è «—».');
    else if (sr) piede.push((sr.partite.length === 1 ? 'La partita n. ' + sr.partite[0] + ' è stata giocata' : 'Le partite n. ' +
      sr.partite.slice().sort(function (a, b) { return a - b; }).join(', ') + ' sono state giocate') + ' prima del registro degli eventi: ai conteggi del registro ' +
      'si aggiungono i loro nemici abbattuti stimati dall\'esperienza e le cadute e le resurrezioni dei contatori del cronista; il resto conta le sole partite col registro.');
    else if (stato === 'parziale' && r.registro && r.registro.dal) piede.push('Il registro degli eventi segue la partita dal ' + giorno(r.registro.dal) + ': i suoi conteggi valgono da allora.');
    html += '<p class="nota-grigia piede-cronaca">Dagli Annali del viandante, ' + esc(U6.dataReale(new Date().toISOString())) + '. ' + esc(piede.join(' ')) + '</p>';
    var box = el('cronaca');
    box.innerHTML = html;
    box.removeAttribute('aria-busy');
  }).catch(function (e) {
    var box = el('cronaca');
    box.removeAttribute('aria-busy');
    box.innerHTML = '<h1 id="titolo-cronaca">Cronaca dell\'Avatar</h1><p class="errore-modulo" role="alert">La cronaca non si è potuta leggere' +
      (e && e.riprova ? ': riprovate fra poco.' : '.') + '</p>';
  });
}());
