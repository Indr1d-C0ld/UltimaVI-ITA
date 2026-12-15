/* Traguardi: la sala delle medaglie (PROGETTO_F5.md 5.5). Catalogo: dati/catalogo.json, traguardi_generali.json e
   traguardi_nuovi.json (255, traguardi_verificati.md: 246 della F5 e 9 della F6.6; i cinque gruppi, senza i sospesi, che dal 1/12/2026 non ce ne sono).
   Sblocchi della partita da api.php?azione=cronaca_sintesi: traguardi, traguardi di carriera (partita 0, validi per
   tutte le partite), avanzamento dei traguardi a soglia (anche dei conteggi del registro del motore, gruppo 5, e dei
   cavalli, gruppo 4: la barra «n/soglia»), statistiche, oggetti chiave posseduti e gli aiuti della partita (D6a: i
   traguardi sbloccati da quando la partita ha avuto un trucco vero portano il segno «con aiuti»). Il livello di
   spoiler e' quello globale (D19, U6.spoiler() di comune.js, scelto nelle Preferenze). */
(function () {
  'use strict';
  var U6 = window.U6, el = U6.el, esc = U6.esc;

  // le quattordici categorie della pagina (PROGETTO_F5.md 4.2, D8), nell'ordine dei filtri, con la tessera e la
  // famiglia del pulsante: la medaglia di un traguardo sbloccato e' il pulsante della sua categoria. 402 («Parla») e
  // 409 («salva») sono gia' pulsanti del gioco, e la famiglia e' la loro; per le altre conta che la tessera si legga
  // sulla faccia (il sestante e le monete d'oro sul salmone quasi spariscono, la sfera di cristallo sul blu). breve e'
  // il nome sotto la carta: nella carta piu' stretta (la scala 3x sul telefono) «Combattimento» e «Sotterranei» non
  // stanno in una riga accanto alla tessera, e vanno a capo al trattino morbido («Combatti-», «mento») invece che
  // dove capita
  var CATEGORIE = [
    { k: 'missioni', nome: 'Missioni', tessera: 571, famiglia: 'blu' },                    // il Libro delle Profezie
    { k: 'viaggi', nome: 'Viaggi', tessera: 614, famiglia: 'salmone' },                    // il sestante
    { k: 'sotterranei', nome: 'Sotterranei', breve: 'Sotter\u00adra\u00adnei', tessera: 1134, famiglia: 'salmone' },   // la scala a pioli (obj 305)
    { k: 'incontri', nome: 'Incontri', tessera: 402, famiglia: 'salmone' },                // «Parla»
    { k: 'virtu', nome: 'Virtù', tessera: 872, famiglia: 'magenta' },                      // una runa: l'ankh e' della sezione
    { k: 'crescita', nome: 'Crescita', tessera: 527, famiglia: 'magenta' },                // lo scudo magico
    { k: 'combattimento', nome: 'Combattimento e bestiario', breve: 'Combatti\u00admento', tessera: 554, famiglia: 'rosso' },   // la spada
    { k: 'magia', nome: 'Magia', tessera: 596, famiglia: 'blu' },                          // il bastone
    { k: 'economia', nome: 'Economia', tessera: 608, famiglia: 'magenta' },                // le monete, come nello zaino
    { k: 'vita', nome: 'Vita quotidiana', tessera: 656, famiglia: 'salmone' },             // le pagnotte
    { k: 'curiosita', nome: 'Curiosità', tessera: 694, famiglia: 'salmone' },              // la sfera di cristallo
    { k: 'segreti', nome: 'Segreti', tessera: 575, famiglia: 'blu' },                      // la chiave
    { k: 'sfide', nome: 'Sfide', tessera: 559, famiglia: 'rosso' },                        // la spada di vetro
    { k: 'carriera', nome: 'Carriera', tessera: 409, famiglia: 'grigio' }                  // «salva»
  ];
  // la voce "ogni categoria" ha l'ankh della sezione
  var OGNI = { k: '', nome: 'Ogni categoria', tessera: 592, famiglia: 'magenta' };
  // la categoria del catalogo (le nove di oggi e le dodici dello studio, traguardi_verificati.md 12.1) -> quella
  // della pagina; una chiave che qui non c'e' diventa una categoria a se', col suo nome, perche' nessun traguardo sparisca
  var DA_CATALOGO = {
    missioni: 'missioni', viaggio: 'viaggi', viaggi: 'viaggi', esplorazione: 'viaggi', sotterranei: 'sotterranei',
    incontri: 'incontri', 'virtù': 'virtu', virtu: 'virtu', karma: 'virtu', crescita: 'crescita',
    combattimento: 'combattimento', bestiario: 'combattimento', magia: 'magia', economia: 'economia',
    vita: 'vita', vita_quotidiana: 'vita', 'vita quotidiana': 'vita', curiosita: 'curiosita', 'curiosità': 'curiosita',
    segreti: 'segreti', sfide: 'sfide', meta: 'carriera', carriera: 'carriera'
  };
  var TESSERA_CASELLA = 410;      // la casella vuota del gioco: il traguardo da sbloccare
  // i gruppi di traguardi_nuovi.json che si mostrano (traguardi_verificati.md 12.4): 1 subito, 2 estensioni del
  // cronista, 3 identita' della partita e carriera, 4 un campo nuovo (i cavalli: l'obj di ogni membro, F5.5) e 5 la
  // telemetria del motore (i conteggi del registro degli eventi, F5.6)
  var GRUPPI_ATTIVI = [1, 2, 3, 4, 5];
  // i livelli di spoiler globali (D19), con i nomi del pannello Preferenze
  var NOMI_SPOILER = ['Nessuno', 'Prudente', 'Tutto'];

  // tutti: i traguardi attivi del catalogo; perId: id -> traguardo. sbloccati: quelli della partita (piu' le spunte a
  // mano); carriera: quelli validi per tutte le partite (le righe con partita 0 della cronaca)
  // cercato: il testo del campo «Cerca» (onda 2), gia' normalizzato
  var tutti = [], perId = {}, sbloccati = {}, carriera = {}, filtroStato = '', filtroCat = '', cercato = '',
    primoGiro = true, partita = 0;
  // categoria della pagina di ogni traguardo (id -> chiave), calcolata una volta col catalogo; daNuovi: i traguardi di
  // traguardi_nuovi.json, che la categoria della pagina ce l'hanno gia'
  var catDi = {}, altreCategorie = [], daNuovi = {};
  // i sotterranei dei traguardi di profondita': ingresso -> { t: il traguardo del fondo (il livello piu' profondo),
  // min: quel livello, carte: tutti i traguardi di profondita' di quell'ingresso }
  var fondoDi = {};
  // dalla cronaca della partita: le statistiche e l'avanzamento dei traguardi a soglia (per le barre "n/soglia"), gli
  // oggetti chiave posseduti almeno una volta (per le rune) e quanti traguardi il
  // cronista ha registrato nella partita (senza le spunte a mano e quelli di carriera: il tipo 'traguardi')
  var stat = {}, oggetti = [], avanzamento = {}, registrati = 0;
  // la partita ha tratti di gioco che il diario non ha visto: i traguardi con una condizione «non» (senza mai una
  // morte, senza perdere karma, in meno di venti ore...) il cronista non li da' piu' (cronista.py, tempo_non_visto)
  var tempoNonVisto = false;
  // gli aiuti della partita (D6a, api.php cronaca_sintesi 'aiuti'): { si, dal } con dal l'istante del primo trucco
  // vero visto dal cronista (null se non si sa: allora valgono per ogni sblocco della partita)
  var aiuti = { si: false, dal: null };
  // il livello di spoiler gia' scritto nella riga che lo spiega (-1: nessuno)
  var spoilerScritto = -1;
  // le partite che la cronaca aveva al giro applicato prima: una partita che non c'era e' nuova
  var viste = {};
  // traguardi segnati a mano da questa pagina: non meritano l'avviso di sblocco
  var aMano = {};
  // vale solo la risposta alla richiesta piu' recente fra quelle arrivate; il giro periodico ne tiene
  // in volo una sola (inCorso: quando e' partita, 0 se nessuna; dopo APPESA ms non blocca piu');
  // la firma dei dati evita di ridisegnare (e perdere fuoco e selezione) se nulla e' cambiato
  var chieste = 0, applicata = 0, inCorso = 0, firma = '';
  var APPESA = 30000;
  // l'istante piu' recente del server al giro applicato prima (il massimo 'ultimo' fra le partite): un
  // traguardo registrato prima di allora non e' uno sblocco appena avvenuto, e' arrivato con una partita
  // unita in questa o divisa da un'altra, e non merita l'avviso. Uno registrato dopo lo merita anche se la
  // scheda e' rimasta ferma a lungo (congelata, sospesa); si confrontano due istanti del server, quindi
  // l'orologio del browser non conta. Il cronista scrive un traguardo e 'ultimo' nello stesso giro, e fra
  // due giri passa almeno un secondo: uno sblocco nuovo ha 'reale' successivo a ogni 'ultimo' gia' visto
  var visto = -Infinity;

  // riscrive un contenitore e rimette il fuoco sul controllo equivalente, se il fuoco era li' dentro
  function riscrivi(id, html) {
    var box = el(id), a = document.activeElement, cerca = '';
    if (a && a !== box && box.contains(a)) {
      ['id', 'cat'].some(function (k) {
        var v = a.getAttribute('data-' + k);
        if (v === null) return false;
        v = '[data-' + k + '="' + CSS.escape(v) + '"]';
        cerca = 'button' + v + ', input' + v;
        return true;
      });
    }
    box.innerHTML = html;
    var b = cerca && box.querySelector(cerca);
    if (b) b.focus();
  }

  // --- categorie ---------------------------------------------------------------------------------------------
  // i viaggi (e l'esplorazione dello studio) che si svolgono sottoterra vanno fra i Sotterranei: un livello da 1 a 5,
  // i livelli visti, i sotterranei visitati, le profondita' e le traversate dei tipi nuovi. Un 'luogo' non conta: il
  // santuario della Spiritualita' sta sulla mappa del livello 1 ma non e' un sotterraneo
  function sottoterra(c) {
    if (!c || typeof c !== 'object') return false;
    if (c.tipo === 'livello') return +c.z >= 1;
    if (c.tipo === 'profondita' || c.tipo === 'traversata') return true;
    if (c.tipo === 'stat') return /^(livelli_[1-5]|dungeon_visitati|prof_.+)$/.test(c.nome || '');
    if (c.tipo === 'tutte' || c.tipo === 'una') return (c.di || []).some(sottoterra);
    return false;
  }

  function categoria(t) {
    var k = t.categoria || (t.segreto ? 'segreti' : 'missioni');
    var c = DA_CATALOGO[k] || DA_CATALOGO[String(k).toLowerCase()] || String(k);
    return c === 'viaggi' && !daNuovi[t.id] && sottoterra(t.condizione) ? 'sotterranei' : c;
  }

  function infoCategoria(k) {
    var tutte = CATEGORIE.concat(altreCategorie);
    for (var i = 0; i < tutte.length; i++) if (tutte[i].k === k) return tutte[i];
    return OGNI;
  }

  // lo sblocco di un traguardo: quelli di carriera stanno nelle righe con partita 0 (traguardi_carriera) e valgono per
  // tutte le partite; un cronista di prima della F5.2 li avrebbe scritti nella partita, e li' si cercano come ripiego
  function sblocco(t) {
    return t.carriera ? carriera[t.id] || sbloccati[t.id] : sbloccati[t.id];
  }

  // --- spoiler -----------------------------------------------------------------------------------------------
  // il livello globale (D19): 0 Nessuno, 1 Prudente (di serie), 2 Tutto
  function livelloSpoiler() {
    var v = typeof U6.spoiler === 'function' ? +U6.spoiler() : 1;
    return v === 0 || v === 2 ? v : 1;
  }
  // quanto anticipa una carta (campo spoiler, traguardi_verificati.md 12.3): 0 niente, 1 un luogo o un fatto, 2 di piu'
  function spoilerDi(t) {
    var v = Math.floor(+t.spoiler || 0);
    return v > 0 ? Math.min(v, 2) : 0;
  }
  // perche' una carta resta fuori dalla griglia: '' si vede (sbloccata, o non anticipa piu' di quanto il livello
  // consente), 'segreto' con «Nessuno» (niente segreti, nemmeno coperti: contratto F5.2 E e pannello Preferenze),
  // 'anticipa' con «Nessuno» le carte con spoiler 1 e 2, con «Prudente» quelle con spoiler 2
  function celata(t, livello) {
    if (sblocco(t)) return '';
    if (livello === 0 && t.segreto) return 'segreto';
    return spoilerDi(t) > livello ? 'anticipa' : '';
  }
  // la riga che dice che cosa nasconde il livello. Il pulsante accanto, che apre le Preferenze, sta in traguardi.php
  // e non si riscrive: chiuso il pannello, il fuoco torna su di lui
  function scriviSpoiler(livello) {
    if (livello === spoilerScritto) return;
    spoilerScritto = livello;
    el('livello-spoiler').innerHTML = 'Livello di spoiler: <strong>' + NOMI_SPOILER[livello] + '</strong>. ' + [
      'I segreti e i traguardi che anticipano luoghi o fatti della storia non si vedono finché non li sblocchi.',
      'I segreti restano coperti, e dei traguardi che anticipano luoghi o fatti della storia si vede solo il titolo.',
      'Si vedono anche i segreti e ogni descrizione.'][livello];
  }
  // sotto la griglia, quante carte della scelta il livello tiene fuori e perche': si sa che ci sono, non che cosa dicono
  function testoCelati(segreti, anticipi, livello) {
    var n = segreti + anticipi, uno = n === 1;
    var perche = !anticipi ? (uno ? 'è segreto' : 'sono segreti') :
      !segreti ? (uno ? 'anticipa' : 'anticipano') + ' luoghi o fatti della storia' :
      segreti + (segreti === 1 ? ' è segreto' : ' sono segreti') + ' e ' + anticipi + (anticipi === 1 ? ' anticipa' : ' anticipano') +
        ' luoghi o fatti della storia';
    return (uno ? 'Un traguardo di questa scelta non si vede: ' : n + ' traguardi di questa scelta non si vedono: ') + perche +
      ', e il livello di spoiler è «' + NOMI_SPOILER[livello] + '». ' + (uno ? 'Si mostrerà quando lo sbloccherai.' :
      'Si mostreranno quando li sbloccherai.');
  }

  // la tessera della medaglia: quella del traguardo (campo tessera del catalogo) se e' nel foglio ridotto, se no quella
  // della categoria (le tessere del catalogo le aggiunge al foglio estrai_grafica.py)
  function tesseraDi(t, c) {
    var n = +t.tessera;
    return n > 0 && U6.icone()[n] ? n : c.tessera;
  }

  // --- piccoli pezzi -----------------------------------------------------------------------------------------
  function conto(lista) {
    return [lista.filter(function (t) { return sblocco(t); }).length, lista.length];
  }
  function percento(q) { return q[1] ? Math.round(100 * q[0] / q[1]) : 0; }

  // una barra di fiamma; il riempimento e' --pieno, che il foglio arrotonda al pixel di gioco. testo: come si legge il
  // valore (di serie "n su massimo")
  function barra(valore, massimo, etichetta, piccola, decorativa, testo) {
    var pc = massimo ? Math.min(100, 100 * valore / massimo) : 0;
    var aria = decorativa ? ' aria-hidden="true"' : ' role="progressbar" aria-valuemin="0" aria-valuemax="' + massimo +
      '" aria-valuenow="' + valore + '" aria-valuetext="' + esc(testo || valore + ' su ' + massimo) + '" aria-label="' + esc(etichetta) + '"';
    return '<div class="barra-fiamma' + (piccola ? ' piccola' : '') + '"' + aria + '><span style="--pieno:' +
      (Math.round(pc * 100) / 100) + '%"></span></div>';
  }

  // "n su soglia" di un traguardo a soglia (4.2: ogni condizione a soglia ha la sua barra): { n, max, etichetta }, o
  // null se la barra non direbbe niente (soglia 1, traguardo gia' sbloccato) o se non si sa ancora nulla. Nell'ordine:
  // - la profondita' di un sotterraneo (sotto);
  // - l'avanzamento che scrive il cronista (memoria 'avanzamento', { id: [n, soglia] }, solo ai cambiamenti);
  // - le statistiche, come prima della F5.2 (critica_estetica.md 9, punto 4);
  // - per il tipo 'traguardi', quelli che il cronista ha registrato nella partita
  function progresso(t) {
    var c = t.condizione || {}, a = avanzamento[t.id];
    if (c.tipo === 'profondita') return profondita(c.ingresso);
    if (sblocco(t)) return null;
    if (Array.isArray(a) && a.length >= 2 && +a[1] > 1) return misura(a[0], a[1], t.titolo);
    if (c.tipo === 'stat' && c.nome && +c.min > 1) return misura(stat[c.nome], c.min, t.titolo);
    if (c.tipo === 'traguardi' && +c.min > 1) return misura(registrati, c.min, t.titolo);
    return null;
  }
  function misura(n, max, etichetta) {
    max = Math.floor(+max);
    return { n: Math.max(0, Math.min(max, Math.floor(+n || 0))), max: max, etichetta: etichetta };
  }
  // le statistiche di tempo si contano in secondi o minuti, ma si leggono in ore: «8/10 ore», non «30000/36000»
  var ORE = { secondi_totali: 3600, sessione_max: 3600, secondi_di_gioco: 3600, minuti_sotto: 60, minuti_notte: 60 };
  // le ore di carriera ({"tipo":"carriera","fatto":"ore","min":10}): la soglia dell'avanzamento dice l'unita' in cui
  // il cronista le conta (10 ore, 600 minuti o 36000 secondi)
  function unitaOre(c, max) {
    var min = +c.min;
    return !(min > 0) ? 0 : max === min * 3600 ? 3600 : max === min * 60 ? 60 : 1;
  }
  // il numero accanto alla barra e come lo si legge: [breve, per esteso]
  function leggiMisura(t, q) {
    var c = t.condizione || {};
    var d = c.tipo === 'stat' ? ORE[c.nome] : c.tipo === 'carriera' && c.fatto === 'ore' ? unitaOre(c, q.max) : 0;
    if (!d) return [q.n + '/' + q.max, q.n + ' su ' + q.max];
    var n = Math.floor(q.n / d), max = Math.round(q.max / d);
    return [n + '/' + max + ' ore', n + (n === 1 ? ' ora' : ' ore') + ' su ' + max];
  }
  // il numero breve come HTML: nella carta piu' stretta va a capo dopo la barra obliqua (traguardi.css, .contatore)
  function numeroBarra(breve) {
    return esc(breve).replace('/', '/<wbr>');
  }
  // I livelli intermedi dei sotterranei non sono traguardi ma una barra (4.2, «Destard 2/4»), sulla carta del fondo e
  // su quella dell'ingresso finche' il fondo non e' toccato: il livello piu' profondo noto, dall'avanzamento di uno dei
  // traguardi di quell'ingresso o dal livello di quelli gia' sbloccati. Il cronista scrive l'avanzamento di ogni
  // traguardo di profondita' da sbloccare con il fondo oltre il livello 1, [livello raggiunto, fondo], anche prima di
  // scendere ([0, 4]: la sua memoria 'profondita' non ha ancora quell'ingresso): prima della prima discesa niente
  // barra, e sulla carta dell'ingresso un «0/4» non direbbe niente. Niente barra nemmeno se la carta del fondo e' fuori
  // dalla griglia per il livello di spoiler (quanto e' profondo il sotterraneo lo direbbe lei)
  function profondita(ingresso) {
    var f = fondoDi[ingresso], n = 0;
    if (!f || !f.t || f.min <= 1 || sblocco(f.t) || celata(f.t, livelloSpoiler())) return null;
    f.carte.forEach(function (t) {
      var a = avanzamento[t.id];
      if (Array.isArray(a)) n = Math.max(n, Math.floor(+a[0]) || 0);
      if (sblocco(t)) n = Math.max(n, +t.condizione.min || 0);
    });
    return n >= 1 ? misura(n, f.min, 'Livello più profondo raggiunto') : null;
  }

  // i bolli sotto la carta: la carriera («tutte le partite»), la spunta a mano, il segreto
  function bolli(t, s, nascosto) {
    var h = '';
    var bollo = function (testo, spiega) {
      return ' <span class="bollo"' + (spiega ? ' title="' + esc(spiega) + '"' : '') + '>' + esc(testo) + '</span>' +
        (spiega ? '<span class="nascosto">: ' + esc(spiega) + '</span>' : '');
    };
    // (non «carriera»: sarebbe il nome della categoria in cui stanno quasi tutti, accanto)
    if (t.carriera) h += bollo('tutte le partite', 'traguardo di carriera: vale una volta sola, per tutte le partite');
    if (!s && !nascosto && tempoNonVisto && !t.carriera && conNon(t.condizione)) {
      h += bollo('non più in questa partita', 'il diario non ha visto tutto il tempo di gioco di questa partita (presa a metà, nata da «nuova» o «dividi», o un salvataggio caricato molto più avanti): questo traguardo si può ottenere in una partita seguita dall\'inizio');
    }
    if (s && conAiuti(t, s)) h += ' <span class="bollo aiuti" title="' + esc(SPIEGA_AIUTI) + '">con aiuti</span><span class="nascosto">: ' + esc(SPIEGA_AIUTI) + '</span>';
    if (s && s.manuale) h += bollo('a mano');
    if (t.segreto && !nascosto) h += bollo('segreto');
    return h;
  }

  // il segno «con aiuti» (D6a): su un traguardo sbloccato quando la sua partita aveva gia' avuto un trucco vero. Lo dice
  // il cronista (colonna 'aiuti' dei traguardi, F5.6: anche per quelli di carriera, che prendono il segno della partita
  // in cui scattano); con una cronaca di prima, per i traguardi della partita, l'istante del primo aiuto (se non si sa,
  // tutti). Mai sulle spunte a mano
  var SPIEGA_AIUTI = 'sbloccato in una partita con aiuti (un trucco vero: modalità dio, lancio illimitato, il menu di Iolo che crea oggetti o cambia flag e attributi)';
  function conAiuti(t, s) {
    if (!s || s.manuale) return false;
    if (typeof s.aiuti === 'number') return s.aiuti === 1;
    if (!aiuti.si || (t.carriera && carriera[t.id] === s)) return false;
    return !aiuti.dal || String(s.reale || '') >= aiuti.dal;
  }

  // la condizione nega un fatto della storia vista dal diario (come incerta() in cronista.py: i contatori tranne
  // giorni, finale e abitanti conosciuti, e i tipi traguardo, traguardi, posseduti, punti, profondita, traversata):
  // con del tempo non visto il cronista non puo' sapere che quel fatto non sia mai successo
  var STORICI = { traguardo: 1, traguardi: 1, posseduti: 1, punti: 1, profondita: 1, traversata: 1 };
  var STAT_NON_STORICHE = { giorni: 1, finale: 1, png_conosciuti: 1 };
  function storica(c) {
    if (!c || typeof c !== 'object') return false;
    if (c.tipo === 'stat') return !STAT_NON_STORICHE[c.nome];
    if (STORICI[c.tipo]) return true;
    var di = c.di;
    return Array.isArray(di) ? di.some(storica) : storica(di);
  }
  function conNon(c) {
    if (!c || typeof c !== 'object') return false;
    if (c.tipo === 'non') return storica(c.di);
    var di = c.di;
    return Array.isArray(di) ? di.some(conNon) : conNon(di);
  }

  // la data di uno sblocco (onda 1, D14: prima erano due date nude, una sopra l'altra, senza dire quale fosse quale):
  // quella di Britannia per esteso («in Britannia il 7 giugno 161, ore 15:15»); la data reale nel suggerimento e per i
  // lettori di schermo. Senza la data di Britannia (un traguardo segnato a mano) si vede la data reale
  function quando(s) {
    var d = s.gioco ? String(s.gioco).split(' ') : [], r = U6.dataReale(s.reale);
    var reale = r ? (s.manuale ? 'Segnato a mano il ' : 'Sbloccato il ') + r : '';
    if (d.length === 2) {
      return '<p class="quando"' + (reale ? ' title="' + esc(reale) + '"' : '') + '>in Britannia il ' + esc(U6.dataGioco(d[0], d[1])) +
        (reale ? '<span class="nascosto">. ' + esc(reale) + '</span>' : '') + '</p>';
    }
    return reale ? '<p class="quando">' + esc(reale) + '</p>' : '';
  }

  // --- disegno -----------------------------------------------------------------------------------------------
  function disegna() {
    var livello = livelloSpoiler();
    var tot = conto(tutti), perCat = {};
    tutti.forEach(function (t) {
      var c = catDi[t.id];
      perCat[c] = perCat[c] || [0, 0];
      perCat[c][1]++;
      if (sblocco(t)) perCat[c][0]++;
    });

    // il riepilogo: "N su M" grande e la barra.
    // I conti sono di tutti i traguardi attivi, anche di quelli che il livello di spoiler tiene fuori dalla griglia
    var html = '<p class="conto"><span class="cifra-grande">' + tot[0] + '</span> su ' + tot[1] + '</p>' +
      barra(tot[0], tot[1], 'Traguardi sbloccati') +
      '<p class="nota-grigia">' + percento(tot) + '% dei traguardi sbloccati</p>';
    var segnati = tutti.filter(function (t) { return conAiuti(t, sblocco(t)); }).length;
    if (aiuti.si) {
      html += '<p class="nota-grigia nota-aiuti">Partita con aiuti: ' + (segnati === 1 ? 'un traguardo porta' : segnati === 0 ?
        'nessun traguardo porta ancora' : segnati + ' traguardi portano') + ' il segno «con aiuti», e i suoi primati non entrano fra quelli di sempre.</p>';
    } else if (segnati) {
      html += '<p class="nota-grigia nota-aiuti">' + (segnati === 1 ? 'Un traguardo di carriera porta' : segnati + ' traguardi di carriera portano') +
        ' il segno «con aiuti»: ' + (segnati === 1 ? 'è scattato' : 'sono scattati') + ' in una partita con aiuti.</p>';
    }
    el('riepilogo').innerHTML = html;

    // i filtri delle categorie: le quattordici sempre (una vuota resta spenta), piu' quelle sconosciute del catalogo
    var scelta = OGNI, qScelta = tot;
    riscrivi('filtro-categorie', [OGNI].concat(CATEGORIE, altreCategorie).map(function (c) {
      var q = c.k ? perCat[c.k] || [0, 0] : tot, si = filtroCat === c.k, vuota = !q[1];
      if (si) { scelta = c; qScelta = q; }
      var detto = c.nome + ': ' + (vuota ? 'ancora nessun traguardo' : 'sbloccati ' + q[0] + ' su ' + q[1]);
      return '<button type="button" class="comando voce-categoria" data-cat="' + esc(c.k) + '" aria-pressed="' + si + '"' +
        (si ? ' data-scelto' : '') + (vuota ? ' disabled' : '') + ' aria-label="' + esc(detto) + '" title="' + esc(detto) + '">' +
        '<span class="pulsante" data-famiglia="' + c.famiglia + '">' + U6.tesseraHtml(c.tessera) + '</span>' +
        '<span class="nome-cat">' + esc(c.nome) + '</span>' +
        (vuota ? '' : barra(q[0], q[1], '', true, true)) +
        '<span class="conta-cat numero">' + (vuota ? '0' : q[0] + '/' + q[1]) + '</span></button>';
    }).join(''));
    // sul telefono i filtri sono solo tessere: il nome della scelta si legge qui sotto
    el('categoria-scelta').textContent = scelta.nome + ' · ' + qScelta[0] + ' su ' + qScelta[1];

    // la griglia: le carte della scelta, meno quelle che il livello di spoiler tiene fuori (contate a parte). Con la
    // ricerca (onda 2) le carte celate non si contano: di loro non si sa se risponderebbero
    var celati = { segreto: 0, anticipa: 0 };
    var lista = tutti.filter(function (t) {
      var s = !!sblocco(t);
      if (!((!filtroStato || (filtroStato === 'si') === s) && (!filtroCat || catDi[t.id] === filtroCat))) return false;
      var perche = celata(t, livello);
      if (perche && !cercato) celati[perche]++;
      return !perche && (!cercato || testoVisibile(t, livello).indexOf(cercato) >= 0);
    }).sort(function (a, b) {
      var sa = sblocco(a), sb = sblocco(b);
      if (!!sa !== !!sb) return sa ? -1 : 1;
      if (sa && sb) return String(sb.reale).localeCompare(String(sa.reale));
      return (a.segreto ? 1 : 0) - (b.segreto ? 1 : 0);
    });
    // la brace corre solo intorno all'ultimo sbloccato (PROGETTO_F5.md 5.3, movimento): su decine di medaglie
    // tremerebbe la pagina
    var recente = '', piuRecente = '';
    tutti.forEach(function (t) {
      var s = sblocco(t);
      if (s && String(s.reale) > piuRecente) { piuRecente = String(s.reale); recente = t.id; }
    });
    // prima che esista una partita un traguardo segnato a mano non avrebbe dove essere salvato
    var bloccata = partita ? '' : ' disabled title="Si potrà segnare quando il cronista avrà aperto la prima partita"';
    riscrivi('griglia', lista.map(function (t) {
      var s = sblocco(t), nascosto = t.segreto && !s && livello < 2, c = infoCategoria(catDi[t.id]);
      // «Prudente»: della carta che anticipa un luogo o un fatto (spoiler 1) si vede il titolo, non la descrizione
      var velata = !s && !nascosto && livello < 2 && spoilerDi(t) > 0;
      var q = nascosto ? null : progresso(t);
      var titolo = nascosto ? '<span class="testo-rune" aria-hidden="true">' + esc(U6.rune('Segreto')) + '</span>' +
        '<span class="nascosto">Traguardo segreto</span>' : esc(t.titolo);
      var descrizione = nascosto ? 'Si rivelerà quando lo sbloccherai.' : velata ?
        'Anticipa un luogo o un fatto della storia: la descrizione si legge quando lo sblocchi, o con lo spoiler «Tutto».' :
        esc(t.descrizione || '');
      // nel documento prima il testo (il titolo e' quello che si cerca), poi la medaglia; la griglia li rimette in fila
      return '<article id="t-' + esc(t.id) + '" tabindex="-1" class="traguardo ' + (s ? 'sbloccato cartiglio' : 'da-sbloccare') + (t.segreto && !s ? ' segreto' : '') +
        (t.id === recente ? ' ultimo' : '') + (t.id === daMostrare ? ' evidenziato' : '') + '">' +
        '<div class="corpo-traguardo"><h3>' + titolo + '</h3>' +
        '<p class="descrizione' + (velata ? ' velata' : '') + '">' + descrizione + '</p>' +
        (q ? '<div class="contatore" data-id="' + esc(t.id) + '">' + barra(q.n, q.max, q.etichetta, true, false, leggiMisura(t, q)[1]) +
          '<span class="numero" aria-hidden="true">' + numeroBarra(leggiMisura(t, q)[0]) + '</span></div>' : '') +
        // la spunta a mano vale per la partita: non per un traguardo di carriera
        (t.manuale && !t.carriera && !nascosto && (!s || s.manuale) ? '<p class="a-mano"><label class="interruttore nota-grigia"><input type="checkbox" class="spunta" data-id="' +
          esc(t.id) + '"' + (s ? ' checked' : '') + bloccata + '> il diario non lo vede da solo: segnalo a mano</label></p>' : '') +
        '</div>' +
        '<div class="medaglia">' + (s ? '<span class="pulsante" data-famiglia="' + c.famiglia + '">' + U6.tesseraHtml(tesseraDi(t, c)) +
          '</span><span class="sigillo-ankh" role="img" aria-label="Sbloccato"></span>' :
          '<span class="casella">' + U6.tesseraHtml(TESSERA_CASELLA, 1, 'Da sbloccare') + '</span>') + '</div>' +
        '<div class="piede-traguardo">' + (s ? quando(s) : '') +
        '<p class="etichette"><span class="categoria-traguardo">' + U6.tesseraHtml(c.tessera, 0.5) +
          '<span class="nome-categoria">' + esc(c.breve || c.nome) + '</span></span>' + bolli(t, s, nascosto) + '</p></div>' +
        '</article>';
    }).join('') || '<p class="vuoto">' + (cercato ? 'Nessun traguardo risponde a «' + esc(el('cerca-traguardi').value.trim()) + '» con questi filtri.' :
      celati.segreto + celati.anticipa ? 'Nessun traguardo da mostrare con questi filtri e questo livello di spoiler.' :
      'Nessun traguardo con questi filtri: cambiate categoria o stato.') + '</p>');
    var conta = cercato ? (lista.length === 1 ? 'Un traguardo risponde' : lista.length + ' traguardi rispondono') + ' alla ricerca.' : '';
    if (el('conta-ricerca').textContent !== conta) el('conta-ricerca').textContent = conta;
    quasiFatti(livello);
    // quanti ne tiene fuori il livello di spoiler
    var nota = el('celati');
    nota.hidden = !(celati.segreto + celati.anticipa);
    nota.textContent = nota.hidden ? '' : testoCelati(celati.segreto, celati.anticipa, livello);
    scriviSpoiler(livello);
  }

  // --- onda 2: la ricerca e «Quasi fatti» ----------------------------------------------------------------------
  // Il testo in cui si cerca e' quello che la carta mostra: niente del titolo di un segreto coperto, niente della
  // descrizione velata dal livello di spoiler (cercando non si scopre cio' che la carta tiene coperto). Il nome della
  // categoria vale anche lui («magia», «virtù»)
  function testoVisibile(t, livello) {
    var s = sblocco(t), nascosto = t.segreto && !s && livello < 2, velata = !s && !nascosto && livello < 2 && spoilerDi(t) > 0;
    var c = infoCategoria(catDi[t.id]);
    return U6.normalizza((nascosto ? 'segreto' : t.titolo || '') + ' ' + (nascosto || velata ? '' : t.descrizione || '') + ' ' + c.nome);
  }
  // «Quasi fatti» (onda 2, la stessa regola del Diario): i traguardi da sbloccare con la barra «n/soglia» piu' avanti,
  // fra quelli che la griglia mostra a questo livello di spoiler (niente segreti coperti, niente carte celate): almeno
  // un passo fatto e non ancora la soglia, dal piu' vicino in proporzione (a pari merito la soglia piu' piccola, poi il
  // titolo: come api_diario.php per il Diario). Dei sotterranei conta la carta del fondo. I primi QUASI; un clic porta
  // alla carta nella griglia
  var QUASI = 5;
  function candidatiQuasi(livello) {
    return tutti.map(function (t) {
      if (sblocco(t) || celata(t, livello) || (t.segreto && livello < 2)) return null;
      var c = t.condizione || {};
      if (c.tipo === 'profondita' && (!fondoDi[c.ingresso] || fondoDi[c.ingresso].t !== t)) return null;
      var q = progresso(t);
      return q && q.n > 0 && q.n < q.max ? { t: t, q: q } : null;
    }).filter(Boolean).sort(function (a, b) {
      return (b.q.n / b.q.max - a.q.n / a.q.max) || (a.q.max - b.q.max) || String(a.t.titolo).localeCompare(String(b.t.titolo));
    }).slice(0, QUASI);
  }
  function quasiFatti(livello) {
    var voci = candidatiQuasi(livello), box = el('quasi-fatti');
    box.hidden = !voci.length;
    riscrivi('lista-quasi', voci.map(function (v) {
      var detto = leggiMisura(v.t, v.q), c = infoCategoria(catDi[v.t.id]);
      return '<li><a href="#t=' + encodeURIComponent(v.t.id) + '" data-id="' + esc(v.t.id) + '" class="voce-quasi">' +
        U6.tesseraHtml(c.tessera, 0.5) + '<span class="titolo-quasi">' + esc(v.t.titolo) + '</span></a>' +
        barra(v.q.n, v.q.max, v.t.titolo, true, false, detto[1]) + '<span class="numero">' + numeroBarra(detto[0]) + '</span></li>';
    }).join(''));
  }

  // le barre "n/soglia" seguono statistiche e avanzamento a ogni giro, senza ridisegnare (il fuoco resta dov'e'); se
  // una barra compare o sparisce cambia la firma e si ridisegna tutto
  function aggiornaContatori() {
    el('griglia').querySelectorAll('.contatore[data-id]').forEach(function (d) {
      var t = perId[d.getAttribute('data-id')], q = t && progresso(t);
      var b = d.querySelector('.barra-fiamma'), n = d.querySelector('.numero');
      if (!q || !b || !n || (+b.getAttribute('aria-valuenow') === q.n && +b.getAttribute('aria-valuemax') === q.max)) return;
      var detto = leggiMisura(t, q);
      b.setAttribute('aria-valuenow', q.n);
      b.setAttribute('aria-valuemax', q.max);
      b.setAttribute('aria-valuetext', detto[1]);
      b.firstChild.style.setProperty('--pieno', (Math.round(10000 * q.n / q.max) / 100) + '%');
      n.innerHTML = numeroBarra(detto[0]);
    });
  }

  // le otto rune delle virtu' si accendono se la runa e' stata posseduta almeno una volta (D15)
  function aggiornaRune() {
    var accese = 0;
    el('rune').querySelectorAll('.runa').forEach(function (r) {
      var si = oggetti.indexOf(+r.getAttribute('data-obj')) >= 0, testo = r.getAttribute('data-nome') + (si ? ': trovata' : ': non ancora trovata');
      if (si) accese++;
      r.classList.toggle('accesa', si);
      if (r.title !== testo) {
        r.title = testo;
        r.querySelector('.nascosto').textContent = testo;
      }
    });
    el('conto-rune').textContent = accese + '/8';
  }

  // uno o pochi sblocchi: un avviso ciascuno; una raffica (salvataggio avanzato caricato): uno solo
  function avviso(vinti) {
    var d = document.createElement('div');
    d.className = 'avviso';
    d.innerHTML = vinti.length === 1 ? '<strong>Traguardo sbloccato</strong><br>' + esc(vinti[0].titolo) :
      '<strong>' + vinti.length + ' traguardi sbloccati</strong><br>' +
      vinti.slice(0, 3).map(function (t) { return esc(t.titolo); }).join(', ') +
      (vinti.length - 3 === 1 ? ' e un altro' : ' e altri ' + (vinti.length - 3));
    el('avvisi').appendChild(d);
    setTimeout(function () { d.classList.add('via'); }, 6000);
    setTimeout(function () { d.remove(); }, 7000);
  }

  // bastano traguardi e partita: cronaca_sintesi non manda gli eventi, che crescono con la partita
  function aggiorna() {
    var n = ++chieste, nuovi = {}, carr = {}, p = 0, elenco = {}, ultimo = -Infinity, st = {}, ogg = [], av = {}, reg = 0, tnv = false,
      ai = { si: false, dal: null };
    return U6.api('cronaca_sintesi').then(function (r) {
      if (r.errore) throw new Error(r.errore);      // cronaca momentaneamente illeggibile: si tiene quel che c'e'
      p = r.partita || 0;
      (r.partite || []).forEach(function (q) {
        elenco[q.id] = true;
        var u = Date.parse(q.ultimo);
        if (u > ultimo) ultimo = u;                  // una data illeggibile non conta
      });
      (r.traguardi || []).forEach(function (s) { nuovi[s.traguardo] = s; });
      reg = Object.keys(nuovi).length;
      // i traguardi di carriera (partita 0); una cronaca di prima della F5.2 non li ha
      (Array.isArray(r.traguardi_carriera) ? r.traguardi_carriera : []).forEach(function (s) {
        if (s && s.traguardo != null) carr[s.traguardo] = s;
      });
      if (r.stat && typeof r.stat === 'object') st = r.stat;
      if (r.avanzamento && typeof r.avanzamento === 'object' && !Array.isArray(r.avanzamento)) av = r.avanzamento;
      if (Array.isArray(r.oggetti)) ogg = r.oggetti.map(Number);
      tnv = r.tempo_non_visto === true;
      if (r.aiuti && r.aiuti.si === true) ai = { si: true, dal: typeof r.aiuti.dal === 'string' ? r.aiuti.dal : null };
      return p ? U6.api('spunte', null, { partita: p }) : { spunte: [] };
    }).then(function (x) {
      if (x.errore) throw new Error(x.errore);
      if (n < applicata) return;                     // e' gia' arrivata la risposta a una richiesta piu' recente
      applicata = n;
      (x.spunte || []).forEach(function (s) {
        if (s.tipo === 'traguardo' && !nuovi[s.chiave]) nuovi[s.chiave] = { reale: s.reale, manuale: true };
      });
      // l'avviso solo per gli sblocchi veri: della stessa partita o di una partita nata a pagina aperta
      // (la prima di tutte, un Avatar nuovo), non al ritorno su una partita vecchia, non per le spunte
      // (fatte qui o in un'altra scheda), non per un traguardo appena segnato a mano qui e non per quelli
      // gia' compiuti prima del diario ('ereditato': cronista al primo stato di una partita, anche nuova o divisa).
      // Quelli di carriera valgono per ogni partita: l'avviso se prima non c'erano, qualunque sia la partita
      var nata = p && p !== partita && (!partita || !viste[p]);
      if (p !== partita) aMano = {};                 // i segni a mano valevano per l'altra partita
      if (!primoGiro) {
        var vinti = tutti.filter(function (t) {
          var diCarriera = t.carriera && carr[t.id], s = diCarriera ? carr[t.id] : nuovi[t.id];
          // con una data illeggibile il confronto e' falso e l'avviso resta, come prima
          if (!s || s.manuale || s.ereditato || aMano[t.id] || Date.parse(s.reale) <= visto) return false;
          if (diCarriera) return !carriera[t.id];
          return (p === partita || nata) && (nata || !sbloccati[t.id]);
        });
        if (vinti.length > 3) avviso(vinti);
        else vinti.forEach(function (t) { avviso([t]); });
      }
      primoGiro = false;
      partita = p;
      viste = elenco;
      visto = ultimo;
      sbloccati = nuovi;
      carriera = carr;
      stat = st;
      oggetti = ogg;
      avanzamento = av;
      tempoNonVisto = tnv;
      registrati = reg;
      aiuti = ai;
      // si ridisegna quando cambiano gli sblocchi o quali carte hanno la barra; i numeri delle barre li
      // aggiorna aggiornaContatori
      var barre = tutti.filter(function (t) { return progresso(t); }).map(function (t) { return t.id; });
      var f = JSON.stringify([p, nuovi, carr, barre, ai]);
      if (f !== firma) { firma = f; disegna(); if (daMostrare) mostraChiesto(); } else { aggiornaContatori(); quasiFatti(livelloSpoiler()); }
      aggiornaRune();
    });
  }

  // il giro periodico: una richiesta per volta, e un errore non lo ferma (si riprova al giro dopo)
  function giro() {
    if (inCorso && Date.now() - inCorso < APPESA) return;
    var mio = inCorso = Date.now();
    aggiorna().catch(function () {
      if (!applicata) {
        el('griglia').innerHTML = '<p class="vuoto">I traguardi non rispondono in questo momento: riprovo da solo fra qualche secondo.</p>';
      }
    }).then(function () { if (inCorso === mio) inCorso = 0; });
  }

  // un gruppo di scelte: la scelta ha la classe e aria-pressed
  function premi(gruppo, attributo, valore) {
    el(gruppo).querySelectorAll('button').forEach(function (x) {
      var si = x.getAttribute(attributo) === valore;
      x.classList.toggle('attivo', si);
      x.setAttribute('aria-pressed', String(si));
    });
  }

  // la ricerca (onda 2): a ogni lettera, un attimo dopo l'ultima; Esc la svuota
  var attesaCerca = 0;
  el('cerca-traguardi').addEventListener('input', function () {
    clearTimeout(attesaCerca);
    attesaCerca = setTimeout(function () {
      cercato = U6.normalizza(el('cerca-traguardi').value.trim());
      scriviHash();
      if (applicata) disegna();
    }, 150);
  });
  el('cerca-traguardi').addEventListener('keydown', function (e) {
    if (e.key === 'Escape' && this.value) { e.preventDefault(); this.value = ''; this.dispatchEvent(new Event('input')); }
  });
  // un «Quasi fatto»: la sua carta nella griglia, senza cambiare i filtri se la mostrano gia'
  el('lista-quasi').addEventListener('click', function (e) {
    var a = e.target.closest('a[data-id]');
    if (!a) return;
    e.preventDefault();
    daMostrare = a.getAttribute('data-id');
    mostraChiesto();
  });
  el('filtro-stato').addEventListener('click', function (e) {
    var b = e.target.closest('[data-stato]');
    if (!b) return;
    filtroStato = b.dataset.stato;
    premi('filtro-stato', 'data-stato', filtroStato);
    scriviHash();
    disegna();
  });
  el('filtro-categorie').addEventListener('click', function (e) {
    var b = e.target.closest('[data-cat]');
    if (!b || b.disabled) return;
    filtroCat = b.dataset.cat;
    scriviHash();
    disegna();
  });

  // Onda 1, D13: i filtri stanno nell'indirizzo (#cat=missioni&stato=si), cosi' restano ricaricando e si possono
  // mandare; #t=<id> apre la griglia su quella carta (dal Diario: «Traguardo sbloccato»), con i filtri che la mostrano
  var daMostrare = null;
  function leggiHash() {
    var h = new URLSearchParams(location.hash.slice(1));
    var st = h.get('stato'), cat = h.get('cat'), t = h.get('t');
    filtroStato = st === 'si' || st === 'no' ? st : '';
    filtroCat = cat && /^[a-z0-9_]+$/.test(cat) ? cat : '';
    daMostrare = t && /^[A-Za-z0-9_.:-]+$/.test(t) ? t : null;
    var q = (h.get('q') || '').slice(0, 80);
    if (el('cerca-traguardi').value !== q) el('cerca-traguardi').value = q;
    cercato = U6.normalizza(q.trim());
    premi('filtro-stato', 'data-stato', filtroStato);
  }
  function scriviHash() {
    var h = new URLSearchParams();
    if (filtroCat) h.set('cat', filtroCat);
    if (filtroStato) h.set('stato', filtroStato);
    if (el('cerca-traguardi').value.trim()) h.set('q', el('cerca-traguardi').value.trim());
    daMostrare = null;
    var nuovo = h.toString();
    if (nuovo !== location.hash.slice(1)) history.replaceState(history.state, '', nuovo ? '#' + nuovo : location.pathname + location.search);
  }
  // dopo il disegno: la carta chiesta in vista e col fuoco. Se i filtri dell'indirizzo la escludevano, si tolgono; se
  // la tiene fuori il livello di spoiler, lo si dice
  function mostraChiesto() {
    if (!daMostrare || !perId[daMostrare]) return;
    var c = document.getElementById('t-' + daMostrare);
    if (!c && (filtroCat || filtroStato || cercato)) {
      filtroCat = ''; filtroStato = ''; cercato = ''; el('cerca-traguardi').value = '';
      premi('filtro-stato', 'data-stato', ''); disegna(); c = document.getElementById('t-' + daMostrare);
    }
    if (c) {
      el('griglia').querySelectorAll('.traguardo.evidenziato').forEach(function (x) { if (x !== c) x.classList.remove('evidenziato'); });
      c.classList.add('evidenziato');
      c.scrollIntoView({ block: 'center' }); c.focus({ preventScroll: true });
    }
    else el('celati').textContent = 'Il traguardo chiesto non si mostra con questo livello di spoiler. ' + el('celati').textContent;
    daMostrare = null;
  }
  leggiHash();
  // solo un indirizzo dei filtri (con «=»): «Vai al contenuto» porta a #contenuto e non deve azzerarli
  window.addEventListener('hashchange', function () {
    if (location.hash && location.hash.indexOf('=') < 0) return;
    leggiHash();
    if (applicata) { disegna(); mostraChiesto(); }
  });
  // il livello di spoiler cambiato nelle Preferenze (o in un'altra scheda): si ridisegna, se c'e' gia' qualcosa
  document.addEventListener('u6:spoiler', function () { if (applicata) disegna(); });
  el('griglia').addEventListener('change', function (e) {
    if (!e.target.classList.contains('spunta')) return;
    var casella = e.target, id = casella.dataset.id, valore = casella.checked;
    if (!partita) { casella.checked = !valore; return; }
    if (valore) aMano[id] = true; else delete aMano[id];
    U6.api('spunta', { tipo: 'traguardo', partita: partita, chiave: id, valore: valore })
      .then(function (r) { if (r.errore) throw new Error(r.errore); })
      .catch(function () { casella.checked = !valore; })        // non salvato: la casella torna com'era
      .then(aggiorna).catch(function () {});
  });

  // un traguardo di traguardi_nuovi.json si mostra se e' dei gruppi attivi e non e' sospeso (D10); quelli di prima
  // della F5 non hanno il gruppo. I sospesi (in attesa di collaudo o taratura) restano nel catalogo ma non si mostrano
  function attivo(t) {
    return !!(t && t.id) && t.sospeso !== true && (t.gruppo == null || GRUPPI_ATTIVI.indexOf(+t.gruppo) >= 0);
  }

  // il catalogo, e il livello di spoiler prima del primo disegno (comune.js lo conosce gia' se la pagina lo porta con
  // se', altrimenti lo chiede al server): senza, una carta velata comparirebbe per un attimo per intero
  Promise.all([U6.dati('catalogo').catch(function () { return { traguardi: [] }; }),
    U6.dati('traguardi_generali').catch(function () { return []; }),
    U6.dati('traguardi_nuovi').catch(function () { return []; }),
    typeof U6.spoilerPronto === 'function' ? U6.spoilerPronto().catch(function () {}) : null]).then(function (r) {
    var ids = {}, note = {}, vecchi = (r[0].traguardi || []).concat(r[1] || []);
    var nuovi = Array.isArray(r[2]) ? r[2] : (r[2] && Array.isArray(r[2].traguardi) ? r[2].traguardi : []);
    CATEGORIE.forEach(function (c) { note[c.k] = true; });
    tutti = vecchi.concat(nuovi).filter(function (t, i) {
      if (!attivo(t) || ids[t.id]) return false;
      ids[t.id] = 1;
      if (i >= vecchi.length) daNuovi[t.id] = true;
      return true;
    });
    tutti.forEach(function (t) {
      var c = catDi[t.id] = categoria(t), k = t.condizione || {};
      perId[t.id] = t;
      if (!note[c]) {
        note[c] = true;
        altreCategorie.push({ k: c, nome: U6.maiuscola(c.replace(/_/g, ' ')), tessera: OGNI.tessera, famiglia: OGNI.famiglia });
      }
      // i sotterranei: il fondo di ogni ingresso e' il traguardo di profondita' con il livello piu' alto
      if (k.tipo === 'profondita' && k.ingresso != null) {
        var f = fondoDi[k.ingresso] = fondoDi[k.ingresso] || { t: null, min: 0, carte: [] };
        f.carte.push(t);
        if (+k.min > f.min) { f.min = +k.min; f.t = t; }
      }
    });
    giro();
    U6.giro(giro, 5000);   // fermo a scheda nascosta, ogni 15 s a gioco spento (onda 1, D4)
  });
}());
