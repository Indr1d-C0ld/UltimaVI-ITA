/* Provviste, riposo e sbornia (F5.4; PROGETTO_F5.md 6.2, proposta 12; critica_meccaniche.md, 12 e 3): quanto si
   mangia ancora, quando il riposo tornera' a curare, quanto ha bevuto chi guida la compagnia.

   Le regole del motore (scummvm-it/engines/ultima/nuvie, «N:»; gli script Lua in devtools/create_ultima/files/ultima6/
   scripts/u6, «L:»):
   - cibo e' ogni oggetto OBJTYPE_FOOD (N:usecode/u6_object_types.h:123-140): diciotto oggetti, bevande comprese (vino
     115, idromele 116, birra 117: N:core/u6_objects.h:148-150). Fra questi l'aglio (67), che e' un reagente
     (N:core/u6_objects.h:99), e l'uovo di drago (417), che chiedono Shubin e Sandy: il portale non li conta mai fra le
     razioni (api.php, provviste(), fa lo stesso);
   - il gioco originale al bivacco non mangia ne' l'aglio ne' l'uovo di drago e non beve vino, idromele o birra: li
     salta, e chi trova solo quelli «non ha cibo» (prova P9, 01/10/2026; traduzione/bug_originali.md, la riga della
     P9). Mangia gli altri tredici cibi, cercandoli in tutta la compagnia;
   - la nostra ScummVM fa lo stesso con la dispensa sicura (studio/COMODITA.md, chiave dispensa_sicura, accesa di serie
     e anche nella modalita' purista, spegnibile a mano; TimedRest::eat e pantry_food, N:core/timed_event.cpp): al
     bivacco niente aglio, uovo ne' bevande, e fra gli altri cibi ognuno prende dal proprio zaino, se no da quello della
     compagnia, in un ordine di preferenza. vivo.json la dice nel campo comodita ({"dispensa_sicura": 1 | 0, …}); senza
     il campo vale quella di serie, accesa. Le razioni non contano quindi le bevande;
   - con la dispensa sicura spenta ScummVM fa come Nuvie, ed e' un difetto rispetto all'originale: al bivacco ogni membro, nell'
     ordine della compagnia, mangia il primo cibo che trova nel proprio zaino, contenitori compresi (N:actors/
     u6_actor.cpp:1608-1622), se no il primo di chi viene prima nella compagnia (N:core/party.cpp:918-925; TimedRest::
     eat), aglio, uovo e bevande compresi. Vino, idromele e birra valgono allora come pasto (sono fra le razioni), e li'
     non ubriacano: fa bere solo use_food (N:usecode/u6_usecode.cpp, U6UseCode::use_food ed eat_food, add_alcohol);
   - alla fine del bivacco guariscono tanti quanti hanno mangiato, se dormono e se il contatore del riposo e' a 0, da
     meta' a quasi tutta la salute che manca; poi il contatore riparte da 12 (TimedRest::~TimedRest). Si mangia anche
     quando non si guarisce;
   - il contatore del riposo scende di uno a ogni ora di gioco (N:core/game_clock.cpp:202-204), anche dormendo (il bivacco
     fa avanzare l'orologio un minuto alla volta, TimedAdvance): un bivacco di almeno N ore, col contatore a N, cura
     gia' alla fine;
   - l'alcol e' quello di chi si comanda (N:core/player.h:58): una bevuta lo alza di uno (eat_food, add_alcohol); scende di
     uno a ogni cambio d'ora dei turni di gioco (L:actor.lua:2192-2213, player_dec_alcohol), non durante il sonno del
     bivacco, che l'orologio lo muove da se'; oltre 3 si barcolla tre passi su quattro, con «Hic!» (N:core/player.cpp:344).
   Cio' che lo stato non porta e' «n.d.».

   I dati: l'oggetto provviste che api.php aggiunge alla risposta dell'azione vivo
     { cibi: { "<obj>": quantita' } | null, razioni: n | null (senza aglio e uovo; senza le bevande
       con la dispensa sicura accesa), riposo_fra_ore: n | null, alcol: n | null }
   e, facoltativi: membri (numeri d'attore, o quanti sono), ordine, comodita (come in vivo.json). Con i cibi le
   razioni il pannello le riconta da se', con la dispensa di adesso. 'ordine' sono i cibi
   nell'ordine in cui li cerca il motore, cioe' quello dell'inventario del vivo (compagnia in ordine, poi zaino e
   contenitori in profondita'):
   [[obj, quantita', attore], ...] (anche oggetti { obj, n | quantita | qta, attore | a }; gli oggetti che non sono cibo
   si saltano, e un cibo non impilabile vale sempre 1; api.php lo da' cosi', con attore null per un vivo.json senza
   l'attore). Con 'ordine' e la dispensa sicura spenta il pannello dice chi mangera' l'aglio o l'uovo e chi berra' al
   prossimo bivacco, o a quale bivacco succedera' la prima volta (la regola di Nuvie, detta come un difetto rispetto
   all'originale); senza attori solo l'avvertenza; con la dispensa accesa dice che al bivacco non si mangiano e non si
   bevono. Controllato contro una simulazione indipendente dei bivacchi su inventari ad albero (5000 casi, 0
   differenze). Quanti sono in compagnia, e le comodita', lo dice lo stato dal vivo:
   quello passato in opzioni.stato o, senza, l'ultimo che cielo.js annuncia con l'evento u6:vivo (se cambia, il
   pannello si riscrive da se'). Le comodita' sono del gioco di adesso: se l'evento u6:vivo ne porta di diverse da
   quelle dello stato passato, il pannello si riscrive anche cosi', con quelle nuove.
   U6.Provviste.calcola(stato) fa lo stesso conto di api.php da uno stato con l'inventario (e ne riporta comodita).

   Interfaccia:
     U6.Provviste.pannello(el, provviste, { stato, compatto: false, titolo })
       la scheda (razioni, bivacchi, riposo, ebbrezza, come la scheda del personaggio, e sotto le spiegazioni), o con
       compatto una riga nel font del gioco con le tessere 656 890 704 642 e la frase intera per i lettori di schermo e
       nel suggerimento; titolo: una didascalia sopra la scheda (di serie nessuna: il rotolo ha gia' il suo titolo)
     U6.Provviste.testo(provviste, { stato })     la frase intera
     U6.Provviste.calcola(stato)                  l'oggetto provviste dallo stato del vivo con l'inventario
     U6.Provviste.bivacchi(provviste, { stato })  la simulazione dei bivacchi (solo con 'ordine'), o null:
       { pieni, prossimo: [{ attore, obj }] (chi mangia aglio o uovo al prossimo bivacco), primo: { bivacco, attore,
       obj } | null (il primo bivacco in cui qualcuno li mangia), bevono: [{ attore, obj }] (chi beve vino, idromele o
       birra al prossimo bivacco), primaBevuta: { bivacco, attore, obj } | null (il primo bivacco in cui qualcuno beve) }
       con la dispensa sicura spenta; con la dispensa accesa { pieni, prossimo: [], primo: null, dispensa: true }
       (aglio, uovo e bevande non si mangiano: pieni e' il conto delle sole razioni) */
(function () {
  'use strict';
  var U6 = window.U6;
  if (!U6) return;

  // i cibi: numero dell'oggetto -> [nome, plurale] (dati/nomi_oggetti.json, coi plurali che li' mancano)
  var CIBI = {
    67: ["testa d'aglio", "teste d'aglio"], 95: ["grappolo d'uva", "grappoli d'uva"], 96: ['burro', 'burro'],
    115: ['vino', 'vino'], 116: ['idromele', 'idromele'], 117: ['birra', 'birra'], 128: ['pagnotta', 'pagnotte'],
    129: ['porzione di carne', 'porzioni di carne'], 130: ['panini', 'panini'], 131: ['torta', 'torta'],
    132: ['formaggio', 'formaggio'], 133: ['prosciutto', 'prosciutto'], 135: ['braciole equine', 'braciole equine'],
    184: ['vasetto di miele', 'vasetti di miele'], 209: ['carne', 'carne'], 210: ['costolette', 'costolette'],
    265: ['pesce', 'pesce'], 417: ['uovo di drago', 'uova di drago']
  };
  var BEVANDE = { 115: 1, 116: 1, 117: 1 };
  var ESCLUSI = { 67: 'è un reagente', 417: 'lo chiedono Shubin e Sandy' };
  // impilabili fra i cibi (dati/impilabili.json; N:core/obj_manager.cpp:575-606): la quantita' e' il numero; per gli
  // altri ogni oggetto conta 1
  var IMPILABILI = { 67: 1, 128: 1, 129: 1 };
  var RIPOSO = 12;          // ore senza cure dopo un bivacco che ha curato (timed_event.cpp:769)
  var SOGLIA_HIC = 3;       // oltre, si barcolla (player.cpp:344)
  var TESSERE = { razioni: 656, bivacchi: 890, riposo: 704, alcol: 642 };   // pagnotta, falo' acceso, letto, birra

  function intero(v) { return v === null || v === undefined || v === '' || typeof v === 'boolean' || !isFinite(+v) ? null : Math.max(0, Math.floor(+v)); }
  function ore(n) { return n === 1 ? 'un\'ora' : n + ' ore'; }
  function volte(n, uno, piu) { return n === 1 ? uno : n + ' ' + piu; }

  // l'ultimo stato dal vivo annunciato da cielo.js (per sapere quanti sono in compagnia)
  var ultimo = null, pannelli = [];

  // --- il conto -------------------------------------------------------------------------------------------------
  // dallo stato del vivo: inventario [obj, qualita', qta, attore, impugnato] in ordine di compagnia e, dentro, di zaino
  // (misc/live_state.cpp, add_objects)
  function calcola(stato) {
    stato = stato || {};
    var inv = Array.isArray(stato.inventario) ? stato.inventario : null;
    var cibi = {}, ordine = [];
    (inv || []).forEach(function (o) {
      if (!Array.isArray(o) || !CIBI[+o[0]]) return;
      var obj = +o[0], n = 1;
      if (IMPILABILI[obj]) n = +o[2] || 0;
      n = Math.max(1, n);
      cibi[obj] = (cibi[obj] || 0) + n;
      ordine.push([obj, n, o.length > 3 ? intero(o[3]) : null]);   // senza l'attore (un vivo.json vecchio): null
    });
    return { cibi: inv ? cibi : null, razioni: inv ? razioni(cibi, dispensaDi(comoditaDi(stato)) !== false) : null,
      riposo_fra_ore: intero(stato.riposo), alcol: intero(stato.alcol), membri: membriDi(stato),
      ordine: inv ? ordine : null, comodita: comoditaDi(stato) };
  }
  // le razioni: i cibi meno l'aglio e l'uovo; senzaBevande anche meno vino, idromele e birra (la dispensa
  // sicura al bivacco non li consuma, come il gioco originale: prova P9)
  function razioni(cibi, senzaBevande) {
    var r = 0;
    Object.keys(cibi || {}).forEach(function (k) {
      if (CIBI[k] && !ESCLUSI[k] && !(senzaBevande && BEVANDE[k])) r += Math.max(0, +cibi[k] || 0);
    });
    return r;
  }
  function membriDi(stato) {
    return stato && Array.isArray(stato.compagnia) && stato.compagnia.length ?
      stato.compagnia.map(function (m) { return +m.n; }) : null;
  }

  // il campo comodita di uno stato (o di un oggetto provviste): { chiave: 1 | 0, … }, o null
  function comoditaDi(o) {
    var c = o && o.comodita;
    return c && typeof c === 'object' && !Array.isArray(c) ? c : null;
  }
  // la dispensa sicura dalle comodita': true accesa, false spenta, null se non lo dicono
  function dispensaDi(c) {
    var v = c ? c.dispensa_sicura : null;
    return v === 1 || v === true || v === '1' ? true : v === 0 || v === false || v === '0' ? false : null;
  }

  // l'oggetto provviste completato con lo stato dal vivo: membri e loro nomi, la dispensa sicura
  function unisci(p, stato) {
    if (!p || typeof p !== 'object') p = stato && Array.isArray(stato.inventario) ? calcola(stato) : {};
    stato = stato || ultimo || null;
    var membri = Array.isArray(p.membri) ? p.membri.map(Number) : membriDi(stato);
    var quanti = membri ? membri.length : intero(p.membri);
    var nomi = {};
    if (stato && Array.isArray(stato.compagnia)) stato.compagnia.forEach(function (m) { nomi[+m.n] = m.nome; });
    var cibi = p.cibi && typeof p.cibi === 'object' ? p.cibi : null;
    // la dispensa sicura. Le comodita' sono del gioco di adesso: prima quelle dello stato dal vivo, poi
    // quelle dell'oggetto provviste (calcola); senza il campo vale quella di serie, accesa (COMODITA.md, D20a)
    var ds = dispensaDi(comoditaDi(stato));
    if (ds === null) ds = dispensaDi(comoditaDi(p));
    var nota = ds !== null, dispensa = ds !== false;
    // con i cibi le razioni si ricontano qui, con la dispensa di adesso (quelle di api.php sono dello stato da cui
    // vengono): con la dispensa le bevande non contano
    var r = cibi ? razioni(cibi, dispensa) : intero(p.razioni);
    return { cibi: cibi, razioni: r, riposo: intero(p.riposo_fra_ore), alcol: intero(p.alcol), membri: membri,
      quanti: quanti || null, nomi: nomi, ordine: ordineDi(p.ordine),
      dispensa: dispensa, dispensaNota: nota, nuvie: !dispensa };
  }

  // 'ordine' di api.php (o di calcola) in [{ obj, n, attore }], solo i cibi: [[obj, quantita', attore], ...] o oggetti
  // { obj, n | quantita | qta, attore | a }. Un cibo impilabile vale la sua quantita' (almeno 1, come in api.php), gli
  // altri 1 per oggetto (TimedRest::eat ne distrugge uno: destroy_obj(food, 1), timed_event.cpp:815). null se manca, o
  // se di un cibo non si sa chi lo porta (un vivo.json vecchio, senza l'attore): chi mangia che cosa non si puo' dire
  function ordineDi(o) {
    if (!Array.isArray(o)) return null;
    var fuori = [], senza = false;
    o.forEach(function (v) {
      var obj, n, a;
      if (Array.isArray(v)) { obj = v[0]; n = v[1]; a = v[2]; }
      else if (v && typeof v === 'object') {
        obj = v.obj !== undefined ? v.obj : v.o;
        n = v.n !== undefined ? v.n : v.quantita !== undefined ? v.quantita : v.qta;
        a = v.attore !== undefined ? v.attore : v.a;
      } else return;
      obj = intero(obj); a = intero(a);
      if (obj === null || !CIBI[obj]) return;
      if (a === null) { senza = true; return; }
      fuori.push({ obj: obj, n: IMPILABILI[obj] ? Math.max(1, intero(n) || 0) : 1, attore: a });
    });
    return senza ? null : fuori;
  }

  // I prossimi bivacchi come li fa il motore, dall'ordine degli oggetti. Con la dispensa sicura spenta,
  // la regola di Nuvie: a ogni bivacco mangiano tutti nell'ordine della compagnia (TimedRest::timed): ognuno il primo
  // cibo del proprio zaino, contenitori compresi in profondita' (U6Actor::inventory_get_food), se no il primo della
  // compagnia (Party::get_food); il cibo sparisce subito, quindi chi viene dopo non lo trova piu'. Si va avanti fino al
  // primo bivacco in cui qualcuno mangia l'aglio o l'uovo e a quello in cui qualcuno beve vino, idromele o birra (al
  // piu' 500, e finche' qualcuno mangia). Da' { pieni (bivacchi pieni prima del primo con aglio o uovo), prossimo:
  // [{ attore, obj }] (chi li mangia al prossimo bivacco, nell'ordine della compagnia), primo: { bivacco, attore, obj } |
  // null, bevono: [{ attore, obj }] (chi beve al prossimo bivacco), primaBevuta: { bivacco, attore, obj } | null } o
  // null. Con la dispensa sicura aglio, uovo e bevande non si mangiano mai: per la simulazione non sono cibo (l'ordine
  // di preferenza della dispensa cambia chi mangia che cosa, non quanti bivacchi sono pieni), e il risultato e'
  // { pieni, prossimo: [], primo: null, dispensa: true }
  function simula(u) {
    if (!u.ordine || !u.membri || !u.membri.length) return null;
    var scorte = u.ordine.filter(function (o) { return !(u.dispensa && (ESCLUSI[o.obj] || BEVANDE[o.obj])); })
      .map(function (o) { return { obj: o.obj, n: o.n, attore: o.attore }; });
    var primoDi = function (a) {   // il primo cibo rimasto nello zaino di a
      for (var i = 0; i < scorte.length; i++) if (scorte[i].attore === a && scorte[i].n > 0) return scorte[i];
      return null;
    };
    // le bevande da seguire: solo con la regola di Nuvie (con la dispensa non ci sono piu')
    var bere = scorte.some(function (o) { return BEVANDE[o.obj]; });
    var pieni = 0, primo = null, prossimo = [], bevono = [], primaBevuta = null;
    for (var b = 1; b <= 500 && (!primo || (bere && !primaBevuta)); b++) {
      var tutti = true, qualcuno = false;
      u.membri.forEach(function (a) {
        var c = primoDi(a);
        for (var m = 0; m < u.membri.length && !c; m++) c = primoDi(u.membri[m]);
        if (!c) { tutti = false; return; }
        c.n--;
        qualcuno = true;
        if (BEVANDE[c.obj]) {
          if (!primaBevuta) primaBevuta = { bivacco: b, attore: a, obj: c.obj };
          if (b === 1) bevono.push({ attore: a, obj: c.obj });
          return;
        }
        if (!ESCLUSI[c.obj]) return;
        if (!primo) primo = { bivacco: b, attore: a, obj: c.obj };
        if (b === 1) prossimo.push({ attore: a, obj: c.obj });
      });
      if (tutti && !primo) pieni++;
      if (!qualcuno) break;
    }
    if (u.dispensa) return { pieni: pieni, prossimo: [], primo: null, dispensa: true };
    return { pieni: pieni, prossimo: prossimo, primo: primo, bevono: bevono, primaBevuta: primaBevuta };
  }
  function bivacchi(provviste, opzioni) { return simula(unisci(provviste, opzioni && opzioni.stato)); }

  // --- le parole ------------------------------------------------------------------------------------------------
  function nomeCibo(obj, n) {
    var c = CIBI[obj];
    return !c ? 'oggetto ' + obj : n === 1 ? c[0] : c[1] + ' ×' + n;
  }
  function elencoCibi(cibi, filtro) {
    return Object.keys(cibi || {}).map(Number).filter(function (k) { return CIBI[k] && +cibi[k] > 0 && filtro(k); })
      .sort(function (a, b) { return +cibi[b] - +cibi[a] || a - b; })
      .map(function (k) { return nomeCibo(k, +cibi[k]); });
  }
  function conArticolo(obj, n) {
    if (n === 1) return (obj === 67 ? 'la ' : "l'") + CIBI[obj][0];
    return 'le ' + n + ' ' + CIBI[obj][1];
  }
  function elenco(a) { return a.length < 2 ? a[0] || '' : a.slice(0, -1).join(', ') + ' e ' + a[a.length - 1]; }
  var ORDINALI = ['', 'primo', 'secondo', 'terzo', 'quarto', 'quinto', 'sesto', 'settimo', 'ottavo', 'nono', 'decimo'];
  function quale(b) {
    return b === 1 ? 'al prossimo bivacco' : b < ORDINALI.length ? 'al ' + ORDINALI[b] + ' bivacco da adesso' :
      'al bivacco numero ' + b + ' da adesso';
  }
  // quello che mangia uno solo (k 1) o ciascuno di k: una testa d'aglio, l'uovo di drago (se ce n'e' uno); le bevande
  // col partitivo: del vino, dell'idromele, della birra
  var SORSI = { 115: 'del vino', 116: 'dell\'idromele', 117: 'della birra' };
  function boccone(obj, u, k) {
    if (SORSI[obj]) return SORSI[obj];
    var uno = obj === 67 ? "una testa d'aglio" : +(u.cibi && u.cibi[obj]) > 1 || k > 1 ? 'un uovo di drago' : "l'uovo di drago";
    return uno + (k > 1 ? ' ciascuno' : '');
  }
  // chi mangia aglio e uovo (o beve) a un bivacco, per cibo: «Dupre mangerebbe una testa d'aglio», «Dupre e Iolo
  // mangerebbero una testa d'aglio ciascuno, e Shamino l'uovo di drago», «Dupre berrebbe della birra e Iolo del vino»
  function chiMangia(pasti, u, nome) {
    var gruppi = [], per = {};
    pasti.forEach(function (p) {
      if (!per[p.obj]) { per[p.obj] = { obj: p.obj, chi: [] }; gruppi.push(per[p.obj]); }
      per[p.obj].chi.push(nome(p.attore));
    });
    var molti = gruppi.some(function (g) { return g.chi.length > 1; });
    var parti = gruppi.map(function (g, i) {
      var verbo = SORSI[g.obj] ? ['berrebbe', 'berrebbero'] : ['mangerebbe', 'mangerebbero'];
      return elenco(g.chi) + (i ? ' ' : ' ' + verbo[g.chi.length > 1 ? 1 : 0] + ' ') + boccone(g.obj, u, g.chi.length);
    });
    return parti.slice(0, -1).join(', ') + (parti.length > 1 ? (molti ? ', e ' : ' e ') : '') + parti[parti.length - 1];
  }

  // le quattro voci: { valore (per la scheda), corto (per la riga), frase, nd }
  function voci(u) {
    var v = {};
    if (u.razioni === null) v.razioni = { valore: 'n.d.', corto: 'n.d.', nd: true, frase: 'razioni non note' };
    else v.razioni = { valore: String(u.razioni), corto: String(u.razioni),
      frase: u.razioni === 0 ? 'nessuna razione' : volte(u.razioni, 'una razione', 'razioni') };
    if (u.razioni === null || !u.quanti) v.bivacchi = { valore: 'n.d.', corto: '', frase: '', nd: true };
    else {
      var pieni = Math.floor(u.razioni / u.quanti);
      v.bivacchi = { valore: String(pieni), corto: String(pieni), pieni: pieni, resto: u.razioni % u.quanti,
        frase: (pieni === 0 ? 'nessun bivacco pieno' : volte(pieni, 'un bivacco pieno', 'bivacchi pieni')) +
          ' per ' + volte(u.quanti, 'una persona', 'persone') };
    }
    if (u.riposo === null) v.riposo = { valore: 'n.d.', corto: 'n.d.', nd: true, frase: 'quando il riposo curi non si sa' };
    else if (u.riposo === 0) v.riposo = { valore: 'cura ora', corto: 'ora',
      frase: 'il riposo cura adesso' };
    else v.riposo = { valore: 'fra ' + u.riposo + ' h', corto: u.riposo + 'h',
      frase: 'il riposo tornerà a curare fra ' + ore(u.riposo) };
    if (u.alcol === null) v.alcol = { valore: 'n.d.', corto: 'n.d.', nd: true, frase: 'ebbrezza non nota' };
    else v.alcol = { valore: u.alcol + (u.alcol > SOGLIA_HIC ? ' Hic!' : ''), corto: u.alcol + (u.alcol > SOGLIA_HIC ? '!' : ''),
      frase: (u.alcol === 0 ? 'sobri' : volte(u.alcol, 'una bevuta', 'bevute') +
        (u.alcol > SOGLIA_HIC ? ', si barcolla' : '')) };
    return v;
  }

  function frase(u, v) {
    return 'Provviste: ' + v.razioni.frase + (v.bivacchi.frase ? ', ' + v.bivacchi.frase : '') + '. ' +
      U6.maiuscola(v.riposo.frase) + '. Ebbrezza: ' + v.alcol.frase + '.';
  }
  function testo(provviste, opzioni) {
    var u = unisci(provviste, opzioni && opzioni.stato);
    return frase(u, voci(u));
  }

  // le spiegazioni sotto la scheda, in frasi
  function spiegazioni(u, v) {
    var f = [], s, nome = function (a) { return u.nomi[a] || 'il n. ' + a; };
    // che cosa manca, e perche'
    if (u.razioni === null) f.push('Lo stato dal vivo non porta l\'inventario: le razioni non si possono contare.');
    if (u.riposo === null || u.alcol === null) f.push('Lo stato dal vivo non dice ' + (u.riposo === null && u.alcol === null ?
      'né il riposo né l\'ebbrezza' : u.riposo === null ? 'il riposo' : 'l\'ebbrezza') + ': il gioco che lo scrive non li conosce ancora.');
    // razioni e bivacchi
    var esclusi = Object.keys(ESCLUSI).map(Number).filter(function (k) { return u.cibi && +u.cibi[k] > 0; });
    var bevande = !!u.cibi && elencoCibi(u.cibi, function (k) { return BEVANDE[k]; }).length > 0;
    if (u.razioni !== null && u.quanti) {
      if (u.razioni === 0 && !esclusi.length && !bevande) f.push('Senza cibo al bivacco non guarisce nessuno: guarisce solo chi ha mangiato.');
      // con la dispensa sicura aglio, uovo e bevande restano nello zaino (sotto)
      else if (u.razioni === 0 && !u.nuvie) f.push('Non ci sono razioni: al bivacco non mangia nessuno, quindi non guarisce nessuno.');
      else if (u.razioni === 0) f.push('Non ci sono razioni: al bivacco guarisce solo chi mangia, e da mangiare ' +
        (esclusi.length > 1 || +u.cibi[esclusi[0]] > 1 ? 'restano ' : 'resta ') +
        esclusi.map(function (k) { return conArticolo(k, +u.cibi[k]); }).join(' e ') + '.');
      else {
        // con aglio o uovo nello zaino il conto vale solo per le razioni: con la regola di Nuvie (la dispensa sicura
        // spenta) il gioco puo' mangiare anche quelli (sotto); con la dispensa il conto e' quello giusto
        s = (esclusi.length && u.nuvie ? 'Contando solo le razioni, per ' : 'Per ') + volte(u.quanti, 'una persona', 'persone') + ' ' +
          (v.bivacchi.pieni === 1 ? 'basta un bivacco pieno' :
          v.bivacchi.pieni ? 'bastano ' + v.bivacchi.pieni + ' bivacchi pieni' : 'non basta un bivacco pieno');
        if (v.bivacchi.resto) s += (v.bivacchi.pieni ? '; al seguente' : ': al primo') + ' mangiano ' +
          (v.bivacchi.resto === 1 ? 'solo il primo' : 'solo i primi ' + v.bivacchi.resto) + ' della compagnia, e guarisce solo chi mangia';
        f.push(s + '.');
      }
    } else if (u.razioni !== null) {
      f.push('Quanti bivacchi bastano si saprà con lo stato della compagnia.');
    }
    // riposo
    if (u.riposo === 0) f.push('Un bivacco adesso cura chi dorme e ha mangiato, da metà a quasi tutta la salute che manca; ' +
      'poi il riposo non cura per ' + RIPOSO + ' ore.');
    else if (u.riposo > 0) f.push('Il riposo tornerà a curare fra ' + ore(u.riposo) + ' di gioco: un bivacco di almeno ' +
      ore(u.riposo) + ' cura già alla fine. Uno più breve fa mangiare lo stesso, senza guarire.');
    // alcol
    if (u.alcol > SOGLIA_HIC) f.push('Chi guidate ha bevuto ' + u.alcol + ' volte e barcolla («Hic!») tre passi su quattro: ' +
      'torna saldo fra ' + ore(u.alcol - SOGLIA_HIC) + ' e sobrio fra ' + ore(u.alcol) + ' di cammino (il sonno del bivacco non conta).');
    else if (u.alcol > 0) f.push('Chi guidate ha bevuto ' + volte(u.alcol, 'una volta', 'volte') + ': ancora saldo (si barcolla ' +
      'oltre le ' + SOGLIA_HIC + ' bevute), sobrio fra ' + ore(u.alcol) + ' di cammino (il sonno del bivacco non conta).');
    // aglio e uovo. Al bivacco la dispensa sicura li salta, come il gioco originale (prova P9); con la dispensa spenta la
    // regola di Nuvie: chi li mangera', dalla simulazione dei bivacchi
    var sim = u.nuvie ? simula(u) : null;
    if (esclusi.length) {
      var loro = esclusi.length > 1 || +u.cibi[esclusi[0]] > 1 ? 'li' : 'lo';
      var cosa = esclusi.length > 1 ? 'l\'aglio e l\'uovo di drago' : esclusi[0] === 67 ? 'l\'aglio' : 'l\'uovo di drago';
      s = 'Non si cont' + (loro === 'lo' ? 'a ' : 'ano ') + esclusi.map(function (k) {
        return conArticolo(k, +u.cibi[k]) + ' (' + ESCLUSI[k] + ')';
      }).join(' e ') + '.';
      if (u.dispensa) {
        // la dispensa sicura: al bivacco non si mangiano mai, e la simulazione non serve
        s += ' Al bivacco ' + (esclusi.length > 1 ? 'non si mangiano né l\'aglio né l\'uovo di drago: li' : cosa + ' non si mangia: lo') +
          ' tiene da parte la dispensa sicura, una comodità che fa come il gioco originale' +
          (u.dispensaNota ? ', e adesso è accesa.' : ', accesa di serie.');
      } else {
        var ma = 'con la dispensa sicura spenta il gioco mangia il primo cibo che trova';
        if (sim && sim.prossimo.length) s += ' Ma ' + ma + ': al prossimo bivacco ' + chiMangia(sim.prossimo, u, nome) + '.';
        else if (sim && sim.primo) s += ' Al prossimo bivacco nessuno ' + loro + ' mangia; ma ' + ma + ': ' + quale(sim.primo.bivacco) +
          ', se le scorte non cambiano, ' + nome(sim.primo.attore) + ' mangerebbe ' + boccone(sim.primo.obj, u, 1) + '.';
        else if (u.razioni === 0) s += ' Ma ' + ma + ': al prossimo bivacco ' + loro + ' mangia.';
        else if (!sim) s += ' Ma ' + ma + ': se ' + (loro === 'li' ? 'vengono' : 'viene') + ' prima nello zaino, o finito il resto, ' + loro + ' mangia.';
      }
      f.push(s);
    }
    // vino, idromele e birra: con la dispensa sicura al bivacco non si bevono, come nel gioco originale (prova P9); con la dispensa
    // spenta valgono come pasto
    if (bevande) {
      s = 'Vino, idromele e birra ';
      if (u.dispensa) s += 'non sono fra le razioni: ' + (esclusi.length ? 'con la dispensa sicura al bivacco non si bevono, come nel gioco originale.' :
        'al bivacco non si bevono, come nel gioco originale, perché la dispensa sicura ' +
        (u.dispensaNota ? 'adesso è accesa.' : 'è accesa di serie.'));
      else {
        s = 'Con la dispensa sicura spenta vino, idromele e birra al bivacco valgono come pasto (e lì non ubriacano): ' +
          'sono fra le razioni';
        if (sim && sim.bevono.length) s += ', e al prossimo bivacco ' + chiMangia(sim.bevono, u, nome) + '.';
        else if (sim && sim.primaBevuta) s += '; al prossimo bivacco nessuno li beve, ma ' + quale(sim.primaBevuta.bivacco) +
          ', se le scorte non cambiano, ' + nome(sim.primaBevuta.attore) + ' berrebbe ' + boccone(sim.primaBevuta.obj, u, 1) + '.';
        else s += '.';
      }
      f.push(s);
    }
    // la regola di Nuvie e' un difetto rispetto all'originale: lo si dice quando conta, cioe' con aglio, uovo o bevande
    if (u.nuvie && (esclusi.length || bevande)) {
      f.push('Così fa Nuvie, cioè ScummVM senza le nostre correzioni, ed è un difetto rispetto al gioco originale, che al bivacco ' +
        'non mangia né l\'aglio né l\'uovo di drago e non beve vino, idromele o birra. Con la dispensa sicura ' +
        'accesa si fa come nell\'originale.');
    }
    return f;
  }

  // --- il disegno -----------------------------------------------------------------------------------------------
  // una mezza tessera in linea con una riga nel font del gioco, a pixel interi (COMPONENTI.md, «Tessere»)
  function mezza(n) {
    if (!U6.icone()[n]) return null;   // solo il foglio ridotto: niente quadrati tratteggiati ne' avvisi
    var t = U6.tessera(n, 0.5);
    t.style.verticalAlign = 'top';
    t.style.position = 'relative';
    t.style.top = 'max(0px, round(down, calc((var(--interlinea) - 16 * var(--pt)) / 2), var(--pixel-schermo)))';
    return t;
  }
  function nodo(tag, classe, testo) {
    var e = document.createElement(tag);
    if (classe) e.className = classe;
    if (testo !== undefined) e.textContent = testo;
    return e;
  }

  // la riga compatta: solo contenuto in linea (sta anche dentro un <button>), in un blocco suo; ogni voce (tessera e
  // valore) resta intera, e se le quattro non entrano nella riga (17 colonne del rotolo) vanno a capo fra una voce e l'altra
  function riga(el, u, v, detta) {
    var p = nodo('span', 'pergamena provviste-riga'), vista = nodo('span');
    p.style.display = 'block';
    p.title = detta;
    vista.setAttribute('aria-hidden', 'true');
    [['razioni', v.razioni], ['bivacchi', v.bivacchi], ['riposo', v.riposo], ['alcol', v.alcol]].forEach(function (c) {
      if (!c[1].corto) return;
      if (vista.childNodes.length) vista.appendChild(document.createTextNode(' '));
      var voce = nodo('span'), t = mezza(TESSERE[c[0]]);
      voce.style.whiteSpace = 'nowrap';
      if (t) voce.appendChild(t);
      voce.appendChild(nodo('span', c[1].nd ? 'spento' : '', c[1].corto));
      vista.appendChild(voce);
    });
    p.appendChild(vista);
    p.appendChild(nodo('span', 'nascosto', detta));
    el.appendChild(p);
  }

  // la scheda: una riga per voce, come la scheda del personaggio (tabella-scheda di base.css), a una colonna sola: la
  // voce a sinistra e il valore a destra di ogni riga, senza colonne comuni, cosi' «Bivacchi» e «~fra 12 h» entrano
  // in un rotolo di 17 caratteri anche insieme; se non entrano il valore va sotto, a destra
  function scheda(el, u, v, titolo) {
    var box = nodo('div', 'provviste'), tab = nodo('table', 'tabella-scheda'), corpo = nodo('tbody');
    tab.style.width = '100%';
    tab.style.marginBottom = 'calc(4 * var(--px))';
    if (titolo) tab.appendChild(nodo('caption', '', titolo));
    [['razioni', 'Razioni'], ['bivacchi', 'Bivacchi'], ['riposo', 'Riposo'], ['alcol', 'Ebbrezza']].forEach(function (c) {
      var x = v[c[0]], tr = nodo('tr'), a = nodo('td'), voce = nodo('span'), b = nodo('span', x.nd ? 'spento' : '', x.valore);
      var t = mezza(TESSERE[c[0]]);
      voce.style.whiteSpace = 'nowrap';
      if (t) { t.style.marginRight = 'var(--px)'; voce.appendChild(t); }
      voce.appendChild(document.createTextNode(c[1]));
      b.style.cssFloat = 'right';
      b.style.whiteSpace = 'nowrap';
      b.style.marginLeft = 'var(--corpo)';
      if (x.nd) b.title = 'non disponibile';
      a.appendChild(voce);
      a.appendChild(nodo('span', 'nascosto', ': '));
      a.appendChild(b);          // a destra, sulla riga della voce se c'entra
      tr.appendChild(a);
      corpo.appendChild(tr);
    });
    tab.appendChild(corpo);
    box.appendChild(tab);
    var mangiare = elencoCibi(u.cibi, function (k) { return !ESCLUSI[k] && !BEVANDE[k]; });
    var bere = elencoCibi(u.cibi, function (k) { return BEVANDE[k]; });
    if (mangiare.length || bere.length) {
      box.appendChild(nodo('p', 'nota-grigia', (mangiare.length ? 'Da mangiare: ' + mangiare.join(', ') + '.' : '') +
        (bere.length ? (mangiare.length ? ' ' : '') + 'Da bere: ' + bere.join(', ') + '.' : '')));
    }
    spiegazioni(u, v).forEach(function (s) { box.appendChild(nodo('p', 'nota-grigia', s)); });
    el.appendChild(box);
  }

  function disegna(el, provviste, opzioni) {
    var u = unisci(provviste, opzioni.stato), v = voci(u);
    el.textContent = '';
    if (opzioni.compatto) riga(el, u, v, frase(u, v));
    else scheda(el, u, v, typeof opzioni.titolo === 'string' ? opzioni.titolo : '');
    return u;
  }

  function pannello(el, provviste, opzioni) {
    if (!el) return;
    opzioni = opzioni || {};
    var u = disegna(el, provviste, opzioni);
    pannelli = pannelli.filter(function (x) { return x.el !== el && x.el.isConnected; });
    // senza uno stato proprio, il pannello dipende dall'ultimo stato dal vivo: se cambia la compagnia (o la dispensa
    // sicura) si riscrive. Con uno stato proprio, solo se l'ultimo stato dal vivo cambia le comodita' (sotto)
    pannelli.push({ el: el, provviste: provviste, opzioni: opzioni, firma: firma(u) });
  }
  function firma(u) { return [u.quanti, (u.membri || []).join(','), u.dispensa, u.dispensaNota].join('|'); }

  // lo stato s con le comodita' di nuovo
  function conComodita(s, nuovo) {
    var c = {}, k;
    for (k in s) if (Object.prototype.hasOwnProperty.call(s, k)) c[k] = s[k];
    c.comodita = nuovo.comodita;
    return c;
  }

  document.addEventListener('u6:vivo', function (e) {
    var s = e && e.detail && e.detail.stato;
    if (!s || typeof s !== 'object') return;
    ultimo = s;
    pannelli = pannelli.filter(function (x) { return x.el.isConnected; });
    pannelli.forEach(function (x) {
      var o = x.opzioni;
      // uno stato proprio (la Mappa passa il suo, e lo rifa' quando cambiano le provviste, la compagnia o le comodita';
      // chi passa uno stato e non lo rifa' resterebbe indietro): le comodita' sono quelle del gioco di adesso. Se
      // l'ultimo stato ne porta altre, il pannello le prende (il menu Comodita' di ScummVM cambia
      // la dispensa senza toccare l'inventario)
      if (o.stato) {
        if (!comoditaDi(s) ||
          JSON.stringify(comoditaDi(o.stato)) === JSON.stringify(comoditaDi(s))) return;
        o = {};
        for (var k in x.opzioni) if (Object.prototype.hasOwnProperty.call(x.opzioni, k)) o[k] = x.opzioni[k];
        o.stato = conComodita(x.opzioni.stato, s);
      }
      var u = unisci(x.provviste, o.stato || null), f = firma(u);
      if (f === x.firma) { x.opzioni = o; return; }
      x.firma = f;
      x.opzioni = o;
      disegna(x.el, x.provviste, o);
    });
  });

  U6.Provviste = { pannello: pannello, testo: testo, calcola: calcola, bivacchi: bivacchi,
    CIBI: CIBI, ESCLUSI: ESCLUSI, BEVANDE: BEVANDE, TESSERE: TESSERE };
}());
