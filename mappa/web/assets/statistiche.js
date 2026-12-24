/* Statistiche: gli «Annali del viandante» (statistiche.php; PROGETTO_F5.md 3, completi con la F5.6).
   In cima la partita (o la Carriera, tutte le partite vive), il periodo (tutto, o una sessione) e la lettura (D2a:
   «la storia», cio' che resta dopo i caricamenti, o «tutto il vissuto», anche i tratti poi annullati; «di serie» la
   storia per uccisioni, oro, incantesimi e gli altri conteggi, tutto il vissuto per il tempo, la presenza, salvataggi e
   caricamenti). Poi la scheda del viandante e i tredici riquadri (3.4), ognuno un <details> che si disegna quando lo si
   apre con i dati che gli servono: il riassunto (api.php?azione=statistiche) per tutti, poi sessioni, serie, calore,
   record e, dal registro del motore (F5.6, METRICHE.md), il cubo dei conteggi, le battaglie, il bestiario e i segni del
   karma; i dati del sito in dati/*.json (nomi, bestiario, libri). Infine il confronto fra partite con la carriera (3.6)
   e l'esportazione. I grafici sono di assets/grafici.js (U6.Grafici).

   Onesta' dei numeri (3.7, D3a, D9a): le stime (dall'esperienza, dai salti) portano il segno «stima».
   Un cronista di prima della F5.6, senza il cubo, lascia l'elenco di cio' che arriva col motore.
   Il registro vale per partita (api.php registro_di()): una partita giocata tutta prima del registro si legge come
   negli Annali della F5.2, con i contatori del cronista e le stime (mai con gli zeri di un cubo che non l'ha vista);
   una partita col registro, anche solo da un certo giorno ('dal', scritto in cima), si legge dal cubo; una sessione
   senza registro scelta come periodo «non e' misurata». Le cadute sono le stesse in ogni riquadro (cadute()). Nella
   carriera il cubo somma le partite col registro e, alle cifre che la F5.2 contava gia', si aggiungono i contatori
   delle partite senza (senzaRegistro()).
   Spoiler (D19): specie, abitanti e testi mai incontrati sono contati e non nominati (sagome, ritratti spenti), salvo
   con il livello «Tutto». Le figure si disegnano dai fogli ridotti (icone.png e sprite.png), mai da tessere.png.
   F6.2: nel riquadro del sapere, «Voci su di te» (il mondo si accorge di te, PROGETTO_F6.md §3.3): le reazioni sentite
   (memoria 'reazioni' del cronista, nel riassunto; nella carriera l'unione) su quelle di dati/reazioni.json, contate per
   bit «già detto» (le due di Anya sullo stesso bit sono una voce sola); le altre, col riassunto, solo con «Tutto». */
(function () {
  'use strict';
  var U6 = window.U6, el = U6.el, esc = U6.esc, G = U6.Grafici, numero = G.numero;

  // --- costanti --------------------------------------------------------------------------------------------------
  var MOTORE = 'arriva con il registro del motore';
  // le cinque fasce del karma (cronista.py FASCE, karma_bar.cpp: 20 punti ciascuna, 99 il massimo)
  var FASCE = [
    { da: 0, a: 19, nome: "Via dell'ombra", classe: 'fascia-0' },
    { da: 20, a: 39, nome: 'Cammino incerto', classe: 'fascia-1' },
    { da: 40, a: 59, nome: 'Viandante onesto', classe: 'fascia-2' },
    { da: 60, a: 79, nome: 'Sentiero della Virtù', classe: 'fascia-3' },
    { da: 80, a: 99, nome: 'Esemplare di Virtù', classe: 'fascia-4' }
  ];
  var LIVELLI = ['Superficie', 'Sotterranei, livello 1', 'Sotterranei, livello 2', 'Sotterranei, livello 3',
    'Sotterranei, livello 4', 'Terra dei Gargoyle'];
  // come CITTA e DUNGEON del cronista (valori 'en' di luoghi.json)
  var CITTA = ['Britain', 'Trinsic', 'Yew', 'Minoc', 'Moonglow', 'Jhelom', 'Skara Brae', 'New Magincia', "Buc's Den",
    'Cove', 'Paws', "Serpent's Hold"];
  var SOTTERRANEI = ['Deceit', 'Despise', 'Destard', 'Wrong', 'Covetous', 'Shame', 'Hythloth'];
  var RUNE = [242, 243, 244, 245, 246, 247, 248, 249];
  var ROMANI = ['', 'I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII'];
  // il libro del gioco, come in incantesimi.js: l'ordine di magic_init (L:magic.lua), il numero dell'incantesimo e'
  // (Cerchio - 1) * 16 + posto, ed e' la qualita' dell'oggetto incantesimo che il cronista ricorda ('incantesimi')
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
  // i 33 nomi brevi del libro (traduzione/scummvm_extra.po, msgctxt "motore/spellbook"), come in incantesimi.js
  var NOMI_BREVI = {
    'Detect Trap': 'Riv. trapp.', 'Dispel Magic': 'Diss. magia', 'Magic Arrow': 'Freccia mag.',
    'Unlock Magic': 'Sblocco mag.', 'Dispel Field': 'Diss. campo', 'Fireball': 'Palla fuoco', 'Magic Lock': 'Blocco mag.',
    'Mass Awaken': 'Risv. massa', 'Mass Sleep': 'Sonno massa', 'Peer': 'Sg. lontano', 'Repel Undead': 'Scacc. morti',
    'Fire Field': 'Campo fuoco', 'Locate': 'Localizzaz.', 'Mass Dispel': 'Diss. massa', 'Poison Field': 'Campo velen.',
    'Sleep Field': 'Campo sonno', 'Energy Field': 'Campo energ.', 'Insect Swarm': 'Sciame ins.',
    'Seance': 'Seduta spir.', 'X-ray': 'V. a raggi X', 'Flame Wind': 'Vento fiamme', 'Mass Protect': 'Prot. massa',
    'Poison Wind': 'Vento velen.', 'Chain Bolt': 'Cat. fulmini', 'Energy Wind': 'Vento energ.',
    'Gate Travel': 'Viagg. port.', 'Mass Curse': 'Maled. massa', 'Mass Invisibility': 'Invis. massa',
    'Wizard Eye': 'Occhio mago', 'Death Wind': 'Vento morte', 'Mass Charm': 'Ammal. massa', 'Mass Kill': 'Morte massa',
    'Summon': 'Evoc. demon.'
  };
  // i primati (3.5): quelli della F5.2 e quelli del motore (F5.6, METRICHE.md §7), nell'ordine dell'albo. titolo,
  // tessera, che cosa misura, come si scrive il valore; dettagli(d) aggiunge cio' che il dettaglio del cronista dice
  // (chi, con che cosa, contro che cosa)
  var RECORD = [
    { k: 'colpo_forte', titolo: 'Il colpo più forte', tessera: 554, misura: 'punti ferita tolti in un colpo, esclusi i colpi da 255',
      valore: function (v) { return conta(v, 'danno', 'danni'); }, dettagli: function (d) { return [chi(d.chi), d.arma != null ? 'con ' + nomeOgg(d.arma) : '', d.contro != null ? 'contro ' + nomeSpecie(d.contro) : '']; } },
    { k: 'spada_di_vetro', titolo: 'La spada di vetro', tessera: 559, misura: 'la creatura più temibile abbattuta con la spada di vetro',
      valore: function (v) { return 'esperienza ' + numero(v); }, dettagli: function (d) { return [d.specie != null ? nomeSpecie(d.specie) : '', chi(d.chi)]; } },
    { k: 'battaglia_lunga', titolo: 'La battaglia più lunga', tessera: 892, misura: 'tempo reale di una battaglia',
      valore: function (v) { return durata(v); }, dettagli: function (d) { return [d.minuti != null ? conta(d.minuti, 'minuto', 'minuti') + ' di gioco' : '', nemiciTesto(d.nemici)]; } },
    { k: 'strage', titolo: 'Strage', tessera: 554, misura: 'nemici abbattuti in una battaglia',
      valore: function (v) { return conta(v, 'nemico', 'nemici'); }, dettagli: function (d) { return [nemiciTesto(d.uccisi)]; } },
    { k: 'nemico_temibile', titolo: 'Il nemico più temibile', tessera: 694, misura: 'la specie più forte abbattuta dalla compagnia',
      valore: function (v) { return 'esperienza ' + numero(v); }, dettagli: function (d) {
        return [d.specie != null ? nomeSpecie(d.specie) : '', chi(d.chi), d.arma != null ? 'con ' + nomeOgg(d.arma) : (d.inc != null ? 'con ' + nomeInc(d.inc) : '')]; } },
    { k: 'mano_ferma', titolo: 'Mano ferma', tessera: 553, misura: 'colpi a segno di fila',
      valore: function (v) { return conta(v, 'colpo', 'colpi'); }, dettagli: function (d) { return [chi(d.chi)]; } },
    { k: 'sul_filo', titolo: 'Sul filo della spada', tessera: 892, misura: 'i punti ferita più bassi dell\'Avatar senza morire',
      valore: function (v) { return conta(v, 'punto ferita', 'punti ferita'); }, dettagli: function (d) { return [d.origine ? 'per ' + nomeOrigine(d.origine) : '']; } },
    { k: 'notte_di_magia', titolo: 'Notte di magia', tessera: 568, misura: 'incantesimi della compagnia in una sessione',
      valore: function (v) { return conta(v, 'incantesimo', 'incantesimi'); } },
    { k: 'cerchio_alto', titolo: 'Il cerchio più alto', tessera: 570, misura: 'dall\'inizio del gioco al primo incantesimo dell\'VIII Cerchio',
      valore: function (v) { return tempoDiGioco(v); }, dettagli: function (d) { return [d.inc != null ? nomeInc(d.inc) : '', chi(d.chi)]; } },
    { k: 'grande_acquisto', titolo: 'Grande acquisto', tessera: 608, misura: 'la spesa più alta in un colpo',
      valore: function (v) { return conta(v, 'moneta', 'monete'); }, dettagli: function (d) { return [d.obj != null ? nomeOgg(d.obj) : '', d.png != null ? 'da ' + nomePng(d.png) : '']; } },
    { k: 'cliente_affezionato', titolo: 'Cliente affezionato', tessera: 608, misura: 'monete spese con lo stesso mercante',
      valore: function (v) { return conta(v, 'moneta', 'monete'); }, dettagli: function (d) { return [d.png != null ? nomePng(d.png) : '']; } },
    { k: 'forziere', titolo: 'Forziere pieno', tessera: 608, misura: 'l\'oro più alto posseduto', valore: function (v) { return conta(v, 'moneta', 'monete'); } },
    { k: 'gran_chiacchierone', titolo: 'Gran chiacchierone', tessera: 402, misura: 'la conversazione più lunga',
      valore: function (v) { return durata(v); }, dettagli: function (d) { return [d.png != null ? 'con ' + nomePng(d.png) : '']; } },
    { k: 'giornata_incontri', titolo: 'Giornata di incontri', tessera: 402, misura: 'abitanti conosciuti in un giorno di gioco', valore: function (v) { return conta(v, 'abitante', 'abitanti'); } },
    { k: 'bibliotecario', titolo: 'Bibliotecario', tessera: 690, misura: 'testi diversi letti in una sessione', valore: function (v) { return conta(v, 'testo', 'testi'); } },
    { k: 'banchetto', titolo: 'Banchetto', tessera: 656, misura: 'pasti della compagnia in un giorno di gioco',
      valore: function (v) { return conta(v, 'pasto', 'pasti'); }, dettagli: function (d) { return [d.giorno ? 'il ' + U6.dataGioco(d.giorno) : '']; } },
    { k: 'sbornia', titolo: 'Sbornia epica', tessera: 689, misura: 'l\'ebbrezza più alta', valore: function (v) { return 'livello ' + numero(v); } },
    { k: 'hic', titolo: 'Hic! Hic! Hic!', tessera: 689, misura: '«Hic!» in una sbornia', valore: function (v) { return conta(v, '«Hic!»', '«Hic!»'); } },
    { k: 'pesca_miracolosa', titolo: 'Pesca miracolosa', tessera: 905, misura: 'pesci presi in una sessione', valore: function (v) { return conta(v, 'pesce', 'pesci'); } },
    { k: 'tocco_leggero', titolo: 'Il tocco leggero', tessera: 575, misura: 'furti riusciti di fila senza essere colti', valore: function (v) { return conta(v, 'furto', 'furti'); } },
    { k: 'maratona', titolo: 'Maratona', tessera: 861, misura: 'la sessione più lunga', valore: function (v) { return durata(v); } },
    { k: 'fedelta', titolo: 'Fedeltà', tessera: 890, misura: 'giorni reali di gioco di fila', valore: function (v) { return conta(v, 'giorno', 'giorni') + ' di fila'; } },
    { k: 'instancabile', titolo: 'Instancabile', tessera: 1785, misura: 'passi in una sessione', valore: function (v) { return conta(v, 'passo', 'passi'); } },
    { k: 'esploratore_lampo', titolo: 'Esploratore lampo', tessera: 614, misura: 'luoghi nuovi in una sessione', valore: function (v) { return conta(v, 'luogo nuovo', 'luoghi nuovi'); } },
    { k: 'traversata', titolo: 'La traversata più lunga', tessera: 688, misura: 'caselle in nave in un solo viaggio', valore: function (v) { return conta(v, 'casella', 'caselle'); } },
    { k: 'volo', titolo: 'Il volo più lungo', tessera: 361, misura: 'caselle in mongolfiera in un solo volo', valore: function (v) { return conta(v, 'casella', 'caselle'); } },
    { k: 'discesa_rapida', titolo: 'Discesa rapida', tessera: 1134, misura: 'tempo reale dall\'inizio al cuore della terra', valore: function (v) { return durata(v); } },
    { k: 'corsa_rune', titolo: 'Corsa alle rune', tessera: 872, misura: 'tempo reale dall\'inizio alle otto rune', valore: function (v) { return durata(v); } },
    { k: 'luce_costante', titolo: 'Luce costante', tessera: 592, misura: 'karma a 99 senza interruzioni', valore: function (v) { return tempoDiGioco(v); } },
    { k: 'risalita', titolo: 'Risalita', tessera: 879, misura: 'dalla Via dell\'ombra all\'Esemplare di Virtù', valore: function (v) { return tempoDiGioco(v); } }
  ];
  // le metriche che di serie (D2a) si leggono in tutto il vissuto: il tempo e la presenza, e i fatti del giocare
  var DI_SERIE_VISSUTO = { salvataggi: 1, caricamenti: 1, trucchi: 1, eventi: 1 };
  // le cause del registro (danni, morti, veleni, karma: TELEMETRIA.md §3), come si leggono
  var CAUSE = { attacco: 'colpi', incantesimo: 'incantesimi', veleno: 'il veleno', fuoco: 'il fuoco', campo: 'i campi di forza',
    trappola: 'le trappole', esplosione: 'le esplosioni', rampicante: 'i rampicanti', trascinato: 'la morsa del corpser',
    cannone: 'le cannonate', sfera: 'la sfera di cristallo', motore: 'il motore', altro: 'altro', palude: 'la palude',
    pozione: 'una pozione', guaritore: 'un guaritore', morte_avatar: 'la morte dell\'Avatar', trucco: 'un trucco',
    aiuto: 'l\'incantesimo Aiuto', lord_british: 'Lord British', furto: 'i furti', guardie: 'le guardie allertate',
    caduto: 'i compagni caduti', specchio: 'gli specchi rotti', borseggio: 'il borseggio', dialogo: 'i dialoghi',
    aggressione: 'un\'aggressione', resistenza: 'l\'arresto rifiutato', '': 'senza causa' };
  var MOTIVI = { tempesta: 'la tempesta', nessun_libro: 'senza il libro in mano', sconosciuto: 'incantesimo sconosciuto',
    libro_vuoto: 'libro vuoto', non_nel_libro: 'non è nel libro', livello: 'livello troppo basso', pm: 'punti magia',
    reagenti: 'reagenti', combattimento: 'in combattimento', veicolo: 'su un mezzo', citta: 'in città', nemici: 'nemici vicini',
    altri: 'altri vicini', solitario: 'da soli', spazio: 'niente spazio', cavallo: 'a cavallo', altro: 'altro' };
  var ESITI = { colpito: 'a segno', sfiorato: 'sfiorati', mancato: 'mancati', ok: 'riusciti', nessun_effetto: 'senza effetto',
    bloccato: 'bloccati', fallito: 'falliti', impossibile: 'impossibili', fuori_portata: 'fuori portata', annullato: 'annullati' };
  var AZIONI = { aperta: 'aperte', chiusa: 'chiuse', sbloccata: 'aperte con la chiave', chiusa_a_chiave: 'trovate chiuse a chiave',
    magica: 'chiuse dalla magia', scoperta: 'segrete scoperte', aperto: 'aperti', chiuso: 'chiusi', sbloccato: 'aperti con la chiave',
    chiuso_a_chiave: 'trovati chiusi a chiave', magico: 'chiusi dalla magia', bloccata: 'chiuse', rotta: 'rotte',
    leva: 'leve', interruttore: 'interruttori', argano: 'argani', sale: 'imbarchi', scende: 'sbarchi', gonfia: 'gonfiate' };
  var TRAPPOLE = { acido: 'acido', veleno: 'veleno', bomba: 'bomba', gas: 'gas' };
  var POZIONI = ['blu', 'rossa', 'gialla', 'verde', 'arancione', 'viola', 'bianca', 'nera'];
  // gli usi curiosi del registro (TELEMETRIA.md §3, le sigle di 'uso')
  var USI = { campana: 'campane suonate', campo_runa: 'campi di forza sciolti', pesce: 'pesci presi', buca: 'buche scavate',
    fontana_scavata: 'fontane scavate', pepita_scavata: 'pepite scavate', desiderio: 'desideri alla fontana', papera: 'paperelle',
    sfera_ferita: 'sfere che feriscono', sfera_vista: 'visioni nella sfera', strumento: 'strumenti suonati', nota: 'note suonate',
    latte: 'secchi di latte', acqua: 'secchi d\'acqua', burro: 'burro fatto', miele: 'miele raccolto', sherry_cavallo: 'Sherry a cavallo',
    behlem_cavallo: 'Beh Lem a cavallo', ventaglio: 'ventagli', sestante: 'punti nave', sguardo_gemma: 'gemme scrutate',
    meridiana_notte: 'meridiane di notte', specchio: 'sguardi allo specchio', polvere: 'barili di polvere', cannone: 'cannonate',
    mongolfiera: 'mongolfiere costruite', telescopio: 'telescopi', colpo_lb: 'colpi a Lord British', specchio_rotto: 'specchi rotti',
    arma_perduta: 'armi andate in pezzi', pietre: '«Pietre» suonata' };
  // gli oggetti dei reagenti (METRICHE.md §3.2), le loro tessere sono 511 + obj (576-583)
  var REAGENTI = [65, 66, 67, 68, 69, 70, 71, 72];
  // che cosa aspetta il registro del motore, riquadro per riquadro, con un cronista di prima della F5.6 (senza il cubo)
  var IN_ARRIVO = {
    compagnia: [{ t: 'Uccisioni per specie, colpi, danni e incantesimi di ogni membro, la corona del migliore della sessione' }],
    viaggi: [{ t: 'Porte aperte e scassinate, forzieri, trappole, leve e argani' }],
    battaglie: [{ t: 'Colpi a segno, sfiorati e mancati; danni per membro e per arma' },
      { t: 'Danni subiti per causa, battaglie, munizioni' }, { t: 'Nemici comparsi e incantesimi nemici subiti' }],
    magia: [{ t: 'Incantesimi lanciati per nome, Cerchio e lanciatore, con gli esiti' },
      { t: 'Lanci negati per motivo' }, { t: 'Reagenti consumati e punti magia spesi' }],
    economia: [{ t: 'Il libro mastro dei mercanti: speso, ricevuto, prezzi; il bilancio per sessione' }],
    sapere: [{ t: 'Conversazioni per abitante, domande e parole chieste' }, { t: 'Libri, pergamene, cartelli e lapidi letti' }],
    vita: [{ t: 'Pasti per cibo e per membro' }, { t: 'Pozioni bevute per colore' }, { t: 'Avvelenamenti per causa e cure' }],
    karma: [{ t: 'Le cause di ogni guadagno e perdita (furti, guardie, compagni caduti, dialoghi)' }],
    bestiario: [{ t: 'Per ogni specie: comparse, uccise (da chi e con che cosa), volte che vi ha ucciso, danni, prima e ultima volta' }]
  };
  // il punto di partenza del gioco: il 4 luglio 161 alle 8:00, in minuti (cronista.AVVIO)
  var AVVIO = (((161 * 12 + 6) * 28 + 3) * 24 + 8) * 60;

  // --- stato -----------------------------------------------------------------------------------------------------
  var riassunto = null;       // la risposta di api.php?azione=statistiche
  var scelta = U6.leggi('statistiche.partita', null);   // null: la piu' recente; 0: la carriera; n: una partita
  var lettura = U6.leggi('statistiche.lettura', 'serie');
  if (['serie', 'storia', 'vissuto'].indexOf(lettura) < 0) lettura = 'serie';
  var periodo = null;         // la sessione scelta (id) o null: tutto. Si ricorda per partita
  var periodi = U6.leggi('statistiche.periodi', null) || {};
  var sessioniPartita = [];   // le sessioni della partita, per la scelta del periodo
  var giro = 0;               // cresce a ogni cambio di partita: le risposte di un giro vecchio si scartano
  var cache = {}, cacheDati = {};
  var disegnati = {};         // riquadro -> { giro, larghezza, spoiler, asse, lettura, periodo } dell'ultimo disegno
  var aperti = U6.leggi('statistiche.aperti', null) || {};
  var asse = U6.leggi('statistiche.asse', 'gioco') === 'reale' ? 'reale' : 'gioco';
  var sceltaCalore = U6.leggi('statistiche.calore', null) || { z: 0, metrica: 'presenza' };
  var livelloBattaglie = +U6.leggi('statistiche.livello_battaglie', 0) || 0;
  var schedaRecord = U6.leggi('statistiche.record', 'partita');
  var ordineBattaglie = U6.leggi('statistiche.ordine_battaglie', null) || { col: 'quando', giu: true };
  var confronto = U6.leggi('statistiche.confronto', null) || { altre: [], misura: 'karma', asse: 'gioco' };
  var tutteBattaglie = false; // la tabella delle battaglie mostra tutte le righe
  var attesaRiprova = 0;
  var persa = false;          // la partita ricordata non c'era piu': la nota lo dice al caricamento dopo
  var N = null;               // i nomi (nomi()), quando sono arrivati

  // --- formati ---------------------------------------------------------------------------------------------------
  function conta(n, uno, tanti) { return numero(n) + ' ' + (Math.round(n) === 1 ? uno : tanti); }
  // un prezzo medio in monete: sotto le dieci con i centesimi che servono («3», «3,33», «0,5»), sopra intero
  function prezzo(v) { return isFinite(v) ? (+v).toLocaleString('it-IT', { maximumFractionDigits: Math.abs(v) < 10 ? 2 : 0 }) : ''; }
  // secondi reali: "42 h 10 min", "25 min", "40 s"
  function durata(s) {
    s = Math.max(0, Math.round(+s || 0));
    if (s < 60) return s + ' s';
    var m = Math.floor(s / 60), h = Math.floor(m / 60);
    m %= 60;
    return h ? numero(h) + ' h' + (m ? ' ' + m + ' min' : '') : m + ' min';
  }
  // minuti di gioco: "3 giorni e 5 h", "7 h 20 min"
  function tempoDiGioco(min) {
    min = Math.max(0, Math.round(+min || 0));
    var g = Math.floor(min / 1440), h = Math.floor(min % 1440 / 60), m = min % 60;
    if (g) return conta(g, 'giorno', 'giorni') + (h ? ' e ' + h + ' h' : '');
    return h ? h + ' h' + (m ? ' ' + m + ' min' : '') : m + ' min';
  }
  // "M-GG-AAAA HH:MM" (colonna gioco del cronista) -> minuti dall'anno 0, mesi di 28 giorni; null se non si legge
  function minutiGioco(t) {
    var m = /^(\d+)-(\d+)-(\d+)(?: (\d+):(\d+))?/.exec(t || '');
    if (!m) return null;
    return (((+m[3] * 12 + (+m[1] - 1)) * 28 + (+m[2] - 1)) * 24 + (+m[4] || 0)) * 60 + (+m[5] || 0);
  }
  var MESI_BREVI = ['gen', 'feb', 'mar', 'apr', 'mag', 'giu', 'lug', 'ago', 'set', 'ott', 'nov', 'dic'];
  function dataDiGioco(min) {
    var g = Math.floor(min / 1440), a = Math.floor(g / 336), r = g % 336;
    return (r % 28 + 1) + ' ' + MESI_BREVI[Math.floor(r / 28)] + ' ' + a;
  }
  function dataBreve(t, conAnno) {
    var d = new Date(t);
    return String(d.getDate()).padStart(2, '0') + '/' + String(d.getMonth() + 1).padStart(2, '0') + (conAnno ? '/' + String(d.getFullYear()).slice(2) : '');
  }
  function ms(iso) { var t = Date.parse(iso || ''); return isNaN(t) ? null : t; }
  // "30/09/26 05:59": nelle cifre, dove «30/09/2026, 05:59» non entra accanto alla tessera (il telefono a scala 3)
  function dataOra(iso) {
    var t = ms(iso);
    if (t === null) return '';
    var d = new Date(t);
    return dataBreve(t, true) + ' ' + String(d.getHours()).padStart(2, '0') + ':' + String(d.getMinutes()).padStart(2, '0');
  }
  // la data di gioco 'M-GG-AAAA HH:MM' per esteso
  function giocoEsteso(g) { return g ? U6.dataGioco.apply(null, String(g).split(' ')) : ''; }
  function fascia(k) { var f = FASCE[0]; FASCE.forEach(function (x) { if (k >= x.da) f = x; }); return f; }
  function somma(o) { return Object.keys(o || {}).reduce(function (s, k) { return s + (+o[k] || 0); }, 0); }
  function pc(a, b) { return b ? Math.round(100 * a / b) : 0; }
  // un contatore che la memoria del cronista non ha: non ancora misurato (un cronista di prima della F5.2)
  function nd() { return '<span class="nd" title="non ancora misurato dal cronista">—</span>'; }
  function bollo(testo, spiega, classe) {
    return '<span class="bollo' + (classe ? ' ' + classe : '') + '"' + (spiega ? ' title="' + esc(spiega) + '"' : '') + '>' + esc(testo) + '</span>' +
      (spiega ? '<span class="nascosto">: ' + esc(spiega) + '</span>' : '');
  }
  function stima() { return bollo('stima', 'dedotto, non misurato', 'stima'); }

  // --- dati ------------------------------------------------------------------------------------------------------
  function parametri(extra) {
    var p = {};
    if (riassunto) p.partita = carriera() ? 0 : riassunto.partita;
    else if (scelta !== null) p.partita = scelta;
    Object.keys(extra || {}).forEach(function (k) { if (extra[k] !== undefined && extra[k] !== null) p[k] = extra[k]; });
    return p;
  }
  // una richiesta all'API, una volta per giro; una risposta con errore diventa un rifiuto (e si puo' ripetere)
  function chiedi(azione, extra) {
    var p = parametri(extra), k = azione + JSON.stringify(p);
    if (!cache[k]) {
      cache[k] = U6.api(azione, null, p).then(function (d) {
        if (!d || d.errore) { delete cache[k]; throw d || { errore: 'risposta vuota' }; }
        return d;
      }, function (e) { delete cache[k]; throw { errore: 'il server non risponde', riprova: true, e: e }; });
    }
    return cache[k];
  }
  // un file di dati/, una volta sola; null se manca
  function dato(nome) {
    if (!cacheDati[nome]) cacheDati[nome] = U6.dati(nome).catch(function () { return null; });
    return cacheDati[nome];
  }
  function carriera() { return !!riassunto && riassunto.partita === 0; }
  // Un contatore della memoria ('stat'). Il cronista ne crea la chiave solo al primo caso: una chiave assente e' uno
  // zero, se il cronista che ha seguito la partita quel contatore lo conosceva. Quelli di CONTATORI li conosce ogni
  // cronista; quelli di CONTATORI_F52 solo il cronista della F5.2, che a ogni campione scrive anche le statistiche
  // derivate (derivate_nuove: compagni_diversi, uccisioni_stimate...): senza quelle la partita non e' mai passata da
  // lui, e il contatore resta null, «non misurato». Nella carriera basta una partita misurata. Ogni altra chiave assente e' null
  var CONTATORI = ['morti', 'resurrezioni', 'riposi', 'portali_rossi', 'portali_lunari', 'compagni_caduti', 'caricamenti',
    'passi', 'esperienza_guadagnata'];
  var CONTATORI_F52 = ['miglia_mare', 'miglia_cielo', 'minuti_sotto', 'minuti_notte', 'karma_perso', 'karma_calo_max',
    'naufragi', 'quasi_morto', 'notti_reali', 'bordo_mondo', 'giro_mondo'];
  function stat(k) {
    var s = riassunto && riassunto.stat || {};
    if (typeof s[k] === 'number') return s[k];
    if (!riassunto || !(riassunto.partite || []).length) return null;
    if (CONTATORI.indexOf(k) >= 0) return 0;
    if (CONTATORI_F52.indexOf(k) >= 0 && misurataF52()) return 0;
    return null;
  }
  function misurataF52() {
    var s = riassunto && riassunto.stat || {};
    return typeof s.compagni_diversi === 'number' || typeof s.uccisioni_stimate === 'number';
  }
  function avatarDi(id) {
    var p = (riassunto && riassunto.partite || []).filter(function (x) { return +x.id === +id; })[0];
    return p ? p.avatar : null;
  }

  // --- il registro degli eventi: da quando valgono i conteggi del cubo (F5.6, api.php registro_di()) ---------------
  // La regola e' per partita. Una partita giocata tutta prima del registro (stato 'assente') si legge come nella F5.2,
  // con i contatori del cronista e le stime; una col registro, anche solo da un certo istante ('parziale', 'dal'), si
  // legge dal cubo, e i conteggi valgono da 'dal'. Una sessione senza registro scelta come periodo non e' misurata: la
  // pagina torna ai contatori della partita intera e lo dice. Nella carriera il cubo somma le partite col registro e,
  // alle cifre che la F5.2 contava gia', si aggiungono i contatori delle partite senza (senzaRegistro())
  // la cronaca ha il cubo (un cronista della F5.6)
  function cronacaConCubo() { return !!(riassunto && riassunto.tabelle && riassunto.tabelle.conteggi); }
  function statoRegistro() { return riassunto && riassunto.registro && riassunto.registro.stato || 'assente'; }
  // la partita (o una partita della carriera) ha il registro: i riquadri che valgono per la partita intera leggono il cubo
  function registroScelto() { return cronacaConCubo() && statoRegistro() !== 'assente'; }
  function sessioneSenzaRegistro(id) {
    var s = sessioniPartita.filter(function (x) { return +x.id === +id; })[0];
    return !!s && s.registro === 0;
  }
  // il periodo scelto e' una sessione senza registro: i suoi conteggi non sono misurati («—», nonMisurato())
  function periodoNonMisurato() { return !!periodo && registroScelto() && sessioneSenzaRegistro(periodo); }
  // i riquadri si disegnano coi conteggi del cubo (con «—» nel periodo non misurato), o come nella F5.2
  function conCubo() { return registroScelto(); }
  function nonMisurato() { return '<span class="nd" title="non misurato: nella sessione scelta il registro degli eventi non c\'era">—</span>'; }
  // nella carriera col registro, il contatore della F5.2 (memoria 'stat', o 'uccisioni_stimate') delle partite giocate
  // senza registro, da aggiungere al cubo (0 se non ce ne sono)
  function partiteSenzaRegistro() {
    var s = carriera() && registroScelto() && riassunto.senza_registro;
    return s && s.partite ? s.partite : [];
  }
  function senzaRegistro(k) {
    if (!partiteSenzaRegistro().length) return 0;
    var s = riassunto.senza_registro;
    return k === 'uccisioni_stimate' ? somma(s.uccisioni_stimate) : +((s.stat || {})[k]) || 0;
  }
  // per una partita col registro solo da un certo istante: il contatore della memoria sull'intera partita (tutto il
  // vissuto, anche prima del registro), come nota, se dice di piu' del cubo
  function notaIntera(k, valore, stimato) {
    if (carriera() || statoRegistro() !== 'parziale') return '';
    var v = k === 'uccisioni_stimate' ? (riassunto.uccisioni_stimate ? somma(riassunto.uccisioni_stimate) : null) : stat(k);
    if (v === null || v <= (valore || 0)) return '';
    return esc('in tutta la partita ' + numero(v) + (stimato ? ' in stima' : '') + ' (contatori del cronista: tutto il vissuto, anche prima del registro)');
  }
  function dataDal() { var d = riassunto && riassunto.registro && riassunto.registro.dal; return d ? dataOra(d) : ''; }
  // l'elenco «n. 1, 2 e 3»
  function elencoNumeri(ids) {
    var n = ids.map(function (x) { return String(x); });
    return 'n. ' + (n.length > 1 ? n.slice(0, -1).join(', ') + ' e ' + n[n.length - 1] : n[0] || '');
  }
  // la spiegazione sotto la riga del registro, quando la sessione scelta come periodo non ha il registro
  function notaNonMisurato() {
    return '<p class="nota-grigia">Nella sessione scelta il registro degli eventi non c\'era (segue questa partita dal ' + esc(dataDal()) +
      '): i suoi conteggi non sono misurati, e si scrivono «—». Le altre cifre valgono per la partita intera; per i conteggi del registro scegliete «Tutto» o un\'altra sessione.</p>';
  }
  // Le cadute dell'Avatar e dei compagni, le stesse in ogni riquadro: col registro dal cubo ('morti' e 'cadute', METRICHE.md
  // §3) nella lettura delle cadute (di serie la storia) e nel periodo (salvo opz.tutto), con quelle evitate ricaricando
  // (il vissuto meno la storia); senza registro, i contatori della memoria (tutto il vissuto, F5.2). Nella carriera col
  // registro si aggiungono i contatori delle partite senza. Promessa di { registro, avatar, compagni, evitate, stima }
  function cadute(opz) {
    opz = opz || {};
    if (!registroScelto()) {
      return Promise.resolve({ registro: false, avatar: stat('morti'), compagni: stat('compagni_caduti'), evitate: 0, evitateAvatar: 0, stima: false });
    }
    if (!opz.tutto && periodoNonMisurato()) {
      return Promise.resolve({ registro: true, avatar: null, compagni: null, evitate: 0, evitateAvatar: 0, stima: false, avatarVissuto: 0, compagniVissuto: 0 });
    }
    var l = letturaDi('morti');
    return Promise.all([cubo(['morti', 'cadute'], opz),
      l === 'vissuto' ? null : cubo(['morti', 'cadute'], { tutto: opz.tutto, sessione: opz.sessione, lettura: 'vissuto' })]).then(function (r) {
      var a = sommaN(r[0].morti) + senzaRegistro('morti'), c = sommaN(r[0].cadute) + senzaRegistro('compagni_caduti');
      var av = r[1] ? sommaN(r[1].morti) + senzaRegistro('morti') : a, cv = r[1] ? sommaN(r[1].cadute) + senzaRegistro('compagni_caduti') : c;
      return { registro: true, avatar: a, compagni: c, evitateAvatar: Math.max(0, av - a), evitate: Math.max(0, av - a) + Math.max(0, cv - c),
        avatarVissuto: av, compagniVissuto: cv, stima: haStima(r[0].morti) || haStima(r[0].cadute) };
    });
  }

  // --- il cubo dei conteggi (F5.6, METRICHE.md) ------------------------------------------------------------------
  // la lettura di una metrica: quella scelta, o di serie (D2a) la storia, e tutto il vissuto per i fatti del giocare
  function letturaDi(metrica) {
    if (lettura !== 'serie') return lettura;
    return DI_SERIE_VISSUTO[metrica] ? 'vissuto' : 'storia';
  }
  // Le righe di piu' metriche del cubo, nel periodo scelto: una richiesta per lettura. opz: { sessione (una sessione
  // diversa dal periodo), tutto (ignora il periodo), lettura (forzata) }. Promessa di { metrica: [righe] } (vuota senza
  // il registro, o per una sessione senza registro)
  function cubo(metriche, opz) {
    opz = opz || {};
    var attivo = registroScelto() && (opz.tutto || !sessioneSenzaRegistro(opz.sessione || periodo));
    if (!attivo) {
      var vuote = {};
      metriche.forEach(function (m) { vuote[m] = []; });
      return Promise.resolve(vuote);
    }
    var perLettura = {};
    metriche.forEach(function (m) { var l = opz.lettura || letturaDi(m); (perLettura[l] = perLettura[l] || []).push(m); });
    var sess = opz.tutto ? null : (opz.sessione || periodo);
    return Promise.all(Object.keys(perLettura).map(function (l) {
      var p = { metriche: perLettura[l].join(','), lettura: l };
      if (sess) { p.ambito = 'sessione'; p.sessione = sess; }
      return chiedi('conteggi', p);
    })).then(function (r) {
      var out = {};
      r.forEach(function (x) { Object.keys(x.metriche || {}).forEach(function (m) { out[m] = x.metriche[m]; }); });
      metriche.forEach(function (m) { if (!out[m]) out[m] = []; });
      return out;
    });
  }
  // la chiave 'chi' di una riga e' della compagnia (METRICHE.md §2: sole cifre, '0' la nave compresa)
  function diCompagnia(k) { return /^\d+$/.test(k || ''); }
  function filtra(righe, f) { return (righe || []).filter(f); }
  function sommaN(righe, campo) { return (righe || []).reduce(function (s, r) { return s + (+r[campo || 'n'] || 0); }, 0); }
  function maxDi(righe) { return (righe || []).reduce(function (s, r) { return r.massimo != null ? Math.max(s, +r.massimo) : s; }, 0); }
  function haStima(righe) { return (righe || []).some(function (r) { return r.stima; }); }
  // totali per chiave: { chiave: { n, somma, massimo, stima } }
  function perChiave(righe, chiave) {
    var o = {};
    (righe || []).forEach(function (r) {
      var k = r[chiave || 'k1'], x = o[k] = o[k] || { n: 0, somma: 0, massimo: null, stima: 0 };
      x.n += +r.n || 0;
      x.somma += +r.somma || 0;
      if (r.massimo != null) x.massimo = Math.max(x.massimo === null ? -Infinity : x.massimo, +r.massimo);
      if (r.stima) x.stima = 1;
    });
    return o;
  }
  function ordinate(o, campo) {
    return Object.keys(o).sort(function (a, b) { return (o[b][campo || 'n'] - o[a][campo || 'n']) || (a < b ? -1 : 1); });
  }
  // il numero di una metrica come HTML, con il segno dell'onesta': «stima» dove e' dedotto.
  // Nel periodo di una sessione senza registro, «—» (valoreSempre(): i conteggi della partita intera, che non cambiano col
  // periodo)
  function valoreDi(metrica, n, righe, f) {
    return periodoNonMisurato() ? nonMisurato() : valoreSempre(metrica, n, righe, f);
  }
  function valoreSempre(metrica, n, righe, f) {
    return esc(f ? f(n) : numero(n)) + (haStima(righe) ? ' ' + stima() : '');
  }
  // i bolli dopo il valore di una barra
  function bolliDi(metrica, righe) {
    return haStima(righe) ? ' ' + stima() : '';
  }
  // la riga in cima a un riquadro con i dati del registro: la lettura e il periodo
  function testaRegistro(metriche) {
    if (!conCubo()) return '';
    var letture = {};
    (metriche || ['uccisioni']).forEach(function (m) { letture[letturaDi(m)] = true; });
    var nomi = { storia: ['la storia', 'ciò che resta dopo i caricamenti'], vissuto: ['tutto il vissuto', 'anche i tratti poi annullati da un caricamento'] };
    var h = Object.keys(letture).map(function (l) { return bollo(nomi[l][0], nomi[l][1], 'lettura'); }).join(' ');
    if (periodo) h += ' ' + bollo(nomePeriodo(), 'i conteggi del registro di questa sessione; il resto vale per la partita intera', 'periodo');
    if (periodoNonMisurato()) h += ' ' + bollo('non misurato', 'in questa sessione il registro degli eventi non c\'era', 'non-misurato');
    return '<p class="riga-registro">' + h + '</p>' + (periodoNonMisurato() ? notaNonMisurato() : '');
  }
  function nomePeriodo() {
    var s = sessioniPartita.filter(function (x) { return +x.id === +periodo; })[0];
    return s ? 'la sessione del ' + dataOra(s.inizio) : 'una sessione';
  }

  // --- i nomi (dati/*.json) --------------------------------------------------------------------------------------
  function nomi() {
    return Promise.all([dato('nomi_oggetti'), dato('personaggi'), dato('incantesimi'), dato('luoghi'), dato('bestiario'),
      dato('album'), dato('sprite'), dato('libri'), dato('reazioni')]).then(function (r) {
      var n = { ogg: r[0] || {}, png: {}, inc: {}, luoghi: {}, specie: {}, album: {}, sprite: r[6] || {}, libri: r[7] || {}, bestiario: r[4] || [],
        reazioni: (r[8] && Array.isArray(r[8].reazioni)) ? r[8].reazioni : [] };
      (r[1] || []).forEach(function (p) { if (p && p.id != null) n.png[p.id] = p.nome || ''; });
      var perNome = {};
      ((r[2] && r[2].incantesimi) || []).forEach(function (s) { perNome[s.nome_en] = s; });
      n.creature = (r[2] && r[2].creature) || [];
      Object.keys(ORDINE_LIBRO).forEach(function (c) {
        ORDINE_LIBRO[c].forEach(function (en, i) {
          var s = perNome[en] || { nome: en, nome_en: en };
          n.inc[(c - 1) * 16 + i] = { nome: s.nome, breve: NOMI_BREVI[en] || s.nome, formula: s.formula || '', cerchio: +c, en: en };
        });
      });
      (r[3] || []).forEach(function (l) { n.luoghi[l.en] = l; });
      (r[4] || []).forEach(function (b) { if (b && b.obj != null) n.specie[b.obj] = b; });
      (r[5] || []).forEach(function (a) { if (a && a.id != null) n.album[a.id] = a; });
      N = n;
      return n;
    });
  }
  function nomeOgg(o, plurale) { var x = N && N.ogg[o]; return x ? (plurale ? x[1] || x[0] : x[0]) : 'oggetto n. ' + o; }
  function nomeSpecie(o, plurale) {
    var b = N && N.specie[o];
    if (b) return plurale ? b.nome_plurale || b.nome : b.nome;
    return nomeOgg(o, plurale);
  }
  function nomePng(n) {
    n = +n;
    if (n === 1) return riassunto && riassunto.avatar || 'l\'Avatar';
    if (n === 0) return 'la nave';
    return N && N.png[n] || 'personaggio n. ' + n;
  }
  function nomeInc(i) { var x = N && N.inc[+i]; return x ? x.nome : 'incantesimo n. ' + i; }
  // l'autore (METRICHE.md §2): un membro, la nave, una specie, un attore senza oggetto, nessuno
  function chi(k) {
    if (k == null) return '';
    k = String(k);
    if (/^\d+$/.test(k)) return nomePng(+k);
    var m = /^specie:(\d+)$/.exec(k);
    if (m) return nomeSpecie(+m[1]);
    m = /^attore:(\d+)$/.exec(k);
    if (m) return nomePng(+m[1]);
    return k ? k : 'nessuno';
  }
  // il mezzo di un danno fatto e l'origine di un danno subito (METRICHE.md §2)
  function nomeOrigine(k) {
    var m = /^arma:(\d+)$/.exec(k || '');
    if (m) return nomeOgg(+m[1]);
    m = /^inc:(\d+)$/.exec(k || '');
    if (m) return nomeInc(+m[1]);
    m = /^causa:(.*)$/.exec(k || '');
    if (m) return CAUSE[m[1]] || m[1].replace(/_/g, ' ');
    return chi(k);
  }
  function nomeLuogo(en) { var l = N && N.luoghi[en]; return l ? l.nome : en; }
  // la tessera di un oggetto: i reagenti 576-583, la nave con l'atto di proprieta' (688: la nave intera e' di sei
  // tessere), gli altri da sprite.json ('tessera', la tessera dell'oggetto, rivolta in basso per gli attori); null se
  // non si sa
  function tesseraOgg(obj) {
    obj = +obj;
    if (REAGENTI.indexOf(obj) >= 0) return 511 + obj;
    if (obj === 412) return 688;
    var t = N && N.sprite && N.sprite.tessera ? N.sprite.tessera[obj] : null;
    return t != null ? +t : null;
  }
  // la tessera di un oggetto, se e' nel foglio ridotto (per le cifre, che vogliono una .tessera)
  function tesseraDi(obj) {
    var t = tesseraOgg(obj);
    return t != null && U6.icone()[t] ? t : null;
  }
  // l'icona di un oggetto per le barre: la tessera del foglio ridotto icone.png, se no disegnata da sprite.png (se i fogli
  // sono gia' caricati: pronteFigure())
  function iconaOgg(obj) {
    var t = tesseraOgg(obj);
    if (t == null) return '';
    if (U6.icone()[t]) return U6.tesseraHtml(t);
    var f = figuraRicordata('t' + t, [[t, 0, 0]], false);
    return f ? imgFigura(f, 1, '', 'figura-icona') : '';
  }
  // i nemici di una battaglia o di un record: "2 draghi, 1 idra"
  function nemiciTesto(o) {
    return Object.keys(o || {}).sort(function (a, b) { return o[b] - o[a]; }).map(function (k) {
      return o[k] + ' ' + nomeSpecie(+k, o[k] !== 1);
    }).join(', ');
  }

  // --- le figure delle creature (dalle tessere del gioco) --------------------------------------------------------
  // Le specie del bestiario (dati/bestiario.json: tessera e, per le creature di piu' tessere, i pezzi come in
  // sprite.json) si disegnano una volta in un'immagine data: dai fogli ridotti, mai dal foglio intero tessere.png
  // (1024x512): icone.png, che ha tutte le tessere del bestiario (estrai_grafica.py, la sezione del bestiario), e
  // sprite.png della Mappa (dati/sprite.json, 'foglio') per gli oggetti che fra le icone non ci sono (armi, cibi,
  // mezzi). La sagoma di una specie mai incontrata e' la stessa figura riempita di un grigio solo (19, su 08 per le
  // ombre interne)
  var fogliPronti = null, figure = {};
  function immagineDi(url) {
    return new Promise(function (ok) {
      var i = new Image();
      i.onload = function () { ok(i); };
      i.onerror = function () { ok(null); };
      i.src = url;
    });
  }
  function fogli() {
    if (!fogliPronti) {
      fogliPronti = Promise.all([immagineDi(U6.immagine('icone')), immagineDi(U6.immagine('sprite'))]).then(function (r) {
        fogliPronti.valore = { icone: r[0], sprite: r[1] };
        return fogliPronti.valore;
      });
    }
    return fogliPronti;
  }
  // dove sta una tessera nei fogli ridotti: [immagine, x, y] in pixel a 1x, o null
  function posto(t) {
    var f = fogliPronti && fogliPronti.valore;
    if (!f) return null;
    var p = U6.icone()[t];
    if (p && f.icone) return [f.icone, p[0], p[1]];
    var s = N && N.sprite, q = s && s.foglio && s.foglio[t], lato = s && s.lato || 16;
    return q && f.sprite ? [f.sprite, q[0] * lato, q[1] * lato] : null;
  }
  // { url, w, h } (w e h in pixel di gioco) della figura di una specie, o null; sola: la sola tessera di fronte
  function figuraDi(obj, sagoma, sola) {
    var b = N && N.specie[obj];
    return figuraRicordata(obj + (sagoma ? 's' : 'c') + (sola ? '1' : ''), b ? (sola || !b.pezzi ? [[b.tessera, 0, 0]] : b.pezzi) : null, sagoma);
  }
  // una figura disegnata una volta sola (ricordata solo a fogli pronti: prima non si sa ancora se c'e')
  function figuraRicordata(k, pezzi, sagoma) {
    if (figure[k] !== undefined) return figure[k];
    var f = disegnaFigura(pezzi, sagoma);
    if (fogliPronti && fogliPronti.valore && N) figure[k] = f;
    return f;
  }
  // la figura di piu' pezzi [tessera, dx, dy]: null se i fogli non sono pronti o se un pezzo non c'e' (una figura a
  // meta' sarebbe sbagliata: resta il segnaposto)
  function disegnaFigura(pezzi, sagoma) {
    if (!pezzi || !pezzi.length || !fogliPronti || !fogliPronti.valore) return null;
    var posti = pezzi.map(function (p) { return posto(+p[0]); });
    if (posti.some(function (q) { return !q; })) return null;
    var x0 = Infinity, y0 = Infinity, x1 = -Infinity, y1 = -Infinity;
    pezzi.forEach(function (p) { x0 = Math.min(x0, p[1]); y0 = Math.min(y0, p[2]); x1 = Math.max(x1, p[1]); y1 = Math.max(y1, p[2]); });
    var c = document.createElement('canvas');
    c.width = (x1 - x0 + 1) * 16;
    c.height = (y1 - y0 + 1) * 16;
    var g = c.getContext && c.getContext('2d');
    if (!g) return null;
    try {
      pezzi.forEach(function (p, i) {
        var q = posti[i];
        g.drawImage(q[0], q[1], q[2], 16, 16, (p[1] - x0) * 16, (p[2] - y0) * 16, 16, 16);
      });
      if (sagoma) {
        var d = g.getImageData(0, 0, c.width, c.height), px = d.data;
        for (var i = 0; i < px.length; i += 4) {
          if (px[i + 3] < 128) { px[i + 3] = 0; continue; }
          var scuro = 0.299 * px[i] + 0.587 * px[i + 1] + 0.114 * px[i + 2] < 50;
          px[i] = px[i + 1] = px[i + 2] = scuro ? 0x55 : 0x65;   // 08 e 19
          px[i + 3] = 255;
        }
        g.putImageData(d, 0, 0);
      }
      return { url: c.toDataURL('image/png'), w: c.width, h: c.height };
    } catch (e) { return null; }
  }
  // l'immagine di una figura a scala intera (scala 1: un pixel della tessera per pixel di gioco)
  function imgFigura(f, scala, alt, classe) {
    if (!f) return '';
    return '<img class="figura' + (classe ? ' ' + classe : '') + '" src="' + f.url + '" alt="' + esc(alt || '') + '" style="width:calc(' +
      f.w * scala + ' * var(--px));height:calc(' + f.h * scala + ' * var(--px))">';
  }
  // l'icona di una specie per le barre: la tessera del foglio ridotto se c'e', se no la tessera di fronte disegnata
  function iconaSpecie(obj) {
    var b = N && N.specie[obj];
    if (b && U6.icone()[b.tessera]) return U6.tesseraHtml(b.tessera);
    var f = figuraDi(obj, false, true);
    return f ? imgFigura(f, 1, '', 'figura-icona') : '';
  }
  function pronteFigure() { return fogli(); }

  // --- pezzi comuni ----------------------------------------------------------------------------------------------
  // le cifre di un riquadro: [{ nome, valore (HTML gia' sicuro), tessera, nota (HTML) }]
  function cifre(voci) {
    voci = voci.filter(Boolean);
    if (!voci.length) return '';
    return '<dl class="cifre">' + voci.map(function (v) {
      return '<div class="cifra">' + (v.tessera ? U6.tesseraHtml(v.tessera) : '<span class="tessera-vuota" aria-hidden="true"></span>') +
        '<dt>' + esc(v.nome) + '</dt><dd><span class="numero">' + v.valore + '</span>' + (v.nota ? ' <span class="nota-cifra">' + v.nota + '</span>' : '') + '</dd></div>';
    }).join('') + '</dl>';
  }
  function valoreONd(v, f) { return v === null || v === undefined ? nd() : esc(f ? f(v) : numero(v)); }

  // L'elenco di cio' che aspetta il registro del motore: con un cronista senza il cubo («in
  // arrivo»), o per una partita giocata prima del registro («col registro», dalla prossima sessione)
  function inArrivo(k) {
    if (conCubo()) return '';
    var voci = IN_ARRIVO[k] || [];
    if (!voci.length) return '';
    var dopo = cronacaConCubo();
    return '<h3>' + (dopo ? 'Col registro degli eventi' : 'In arrivo') + '</h3>' +
      (dopo ? '<p class="nota-grigia">' + (carriera() ? 'Le partite della carriera sono state giocate' : 'Questa partita è stata giocata') +
        ' prima del registro: queste cifre si contano dalla prossima sessione.</p>' : '') + '<ul class="in-arrivo">' + voci.map(function (v) {
      return '<li><span class="bollo">motore</span> ' + esc(v.t) + (dopo ? ': dalla prossima sessione.' : ': con il registro del motore.') + '</li>';
    }).join('') + '</ul>';
  }

  function vuoto(t) { return '<p class="vuoto">' + esc(t) + '</p>'; }
  // Perche' una tabella della F5.2 (sessioni, serie) non ha righe per la partita (o per la carriera): 'prima', la cronaca
  // non ha la tabella; 'nessuna', la partita non ha ancora sessioni; 'vecchie', le sue sessioni sono tutte di prima della
  // tabella; null, nessuna delle tre
  function senzaRighe(tabella) {
    var s = riassunto.sessioni || {};
    if (!(riassunto.tabelle || {})[tabella]) return 'prima';
    if (s.in_tabella > 0) return null;
    return s.numero > 0 ? 'vecchie' : 'nessuna';
  }
  function soloPartita(cosa) {
    return '<p class="nota-grigia">' + esc(cosa) + ' si guarda per una partita: sceglietela in cima alla pagina.</p>';
  }
  // un titolo di sezione dentro un riquadro
  function h3(t) { return '<h3>' + esc(t) + '</h3>'; }

  // la larghezza utile di un riquadro, in pixel di gioco
  function larghezzaDi(corpo) {
    var px = U6.pixel() || 2;
    return Math.max(96, Math.floor(corpo.clientWidth / px));
  }
  // La larghezza in pixel di gioco decide l'impaginazione, a ogni scala e densita' (statistiche.css): sotto i 280
  // pixel di gioco per i riquadri (annali-medi) la riga del codex va a capo; sotto i 132 (annali-stretti) cio' che sta
  // accanto a una tessera va sotto
  var MEDI = 280, STRETTI = 132;
  function misuraStretti() {
    var r = el('riquadri'), l = r.clientWidth / (U6.pixel() || 2);
    r.parentNode.classList.toggle('annali-medi', l > 0 && l < MEDI);
    r.parentNode.classList.toggle('annali-stretti', l > 0 && l < STRETTI);
  }

  // --- la scelta della partita, del periodo e della lettura ------------------------------------------------------
  function nomePartita(p) {
    return p.avatar + ' · dal ' + dataBreve(ms(p.inizio) || 0, true) + ' · n. ' + p.id +
      (p.impronta && p.impronta.aiuti ? ' · con aiuti' : '');
  }
  function disegnaScelta() {
    var s = el('partita'), partite = riassunto.partite || [];
    s.innerHTML = ['<option value="0">Carriera: tutte le partite</option>'].concat(partite.map(function (p) {
      return '<option value="' + p.id + '">' + esc(nomePartita(p)) + '</option>';
    })).join('');
    s.value = String(riassunto.partita);
    if (s.value !== String(riassunto.partita)) s.value = '0';
    s.disabled = !partite.length;
  }
  // le sessioni senza registro restano nel menu (i primati della F5.2 ci sono), con il segno: scelte, i conteggi del
  // registro si scrivono «—», non misurati (valoreDi(), notaNonMisurato())
  function disegnaPeriodo() {
    var s = el('periodo');
    var voci = ['<option value="">Tutto</option>'].concat(sessioniPartita.slice().reverse().map(function (x) {
      return '<option value="' + x.id + '">Sessione del ' + esc(dataOra(x.inizio)) +
        (x.secondi ? ', ' + esc(durata(x.secondi)) : '') + (x.registro === 0 && registroScelto() ? ' (senza registro)' : '') + '</option>';
    }));
    s.innerHTML = voci.join('');
    s.value = periodo ? String(periodo) : '';
    s.disabled = carriera() || !sessioniPartita.length || !registroScelto();
    s.title = carriera() ? 'Il periodo si sceglie per una partita' :
      !cronacaConCubo() ? 'Il periodo vale per i conteggi del registro del motore, che questa cronaca non ha ancora' :
      !registroScelto() ? 'Il periodo vale per i conteggi del registro del motore: questa partita è stata giocata prima del registro' : '';
  }
  function disegnaLettura() {
    // senza partite la lettura non cambia nulla e le sue note parlerebbero di partite che non ci sono (onda 1, D11)
    var senzaPartite = !!riassunto && !(riassunto.partite || []).length, scelta = document.querySelector('.scelta-lettura');
    if (scelta) scelta.hidden = senzaPartite;
    el('spiega-lettura').hidden = senzaPartite;
    el('lettura').querySelectorAll('[data-lettura]').forEach(function (b) {
      var si = b.getAttribute('data-lettura') === lettura;
      b.classList.toggle('attivo', si);
      b.setAttribute('aria-pressed', String(si));
    });
    el('spiega-lettura').textContent = {
      serie: 'Di serie: la storia (ciò che resta dopo i caricamenti) per uccisioni, oro, incantesimi e gli altri conteggi; tutto il vissuto per il tempo, la presenza, salvataggi e caricamenti.',
      storia: 'La storia: ciò che resta dopo i caricamenti, senza i tratti poi annullati. Il tempo e la presenza restano quelli vissuti.',
      vissuto: 'Tutto il vissuto: anche i tratti di gioco poi annullati da un caricamento.'
    }[lettura] + (conCubo() || !riassunto ? '' : !cronacaConCubo() ? ' La lettura vale per i conteggi del registro del motore, che questa cronaca non ha ancora.' :
      ' La lettura vale per i conteggi del registro del motore: ' + (carriera() ? 'le partite della carriera sono state giocate' : 'questa partita è stata giocata') + ' prima del registro.');
  }
  function aggiornaEsporta() {
    var p = carriera() ? 0 : riassunto.partita;
    el('esporta-csv').href = 'api.php?azione=esporta&partita=' + p + '&formato=csv';
    el('esporta-json').href = 'api.php?azione=esporta&partita=' + p + '&formato=json';
    el('esporta-cronaca').href = 'cronaca_avatar.php?partita=' + p;
  }

  // --- la scheda del viandante -----------------------------------------------------------------------------------
  function barraKarma(k) {
    var f = fascia(k), n = FASCE.indexOf(f);
    return '<span class="barra-karma" role="img" aria-label="Karma ' + k + ': ' + esc(f.nome) + '">' + FASCE.map(function (x, i) {
      return '<span class="' + (i <= n ? x.classe : 'spenta') + '"></span>';
    }).join('') + '</span>';
  }
  function ritrattoAvatar(p, grande) {
    var r = p && p.impronta && p.impronta.ritratti || [];
    var n = r.length ? r[r.length - 1] : null;
    if (typeof n === 'number' && n >= 0 && n <= 11) {
      return '<img class="ritratto' + (grande ? '' : ' piccolo') + '" src="assets/u6/ritratti/avatar-' + n + '.png" width="56" height="64" alt="Ritratto di ' + esc(p.avatar) + '">';
    }
    return '<span class="ritratto-mancante' + (grande ? '' : ' piccolo') + '">' + U6.tesseraHtml(1785, grande ? 2 : 1, 'Ritratto non ancora noto') + '</span>';
  }

  function disegnaViandante() {
    var box = el('viandante'), d = riassunto, s = d.sessioni || {};
    box.removeAttribute('aria-busy');
    if (!d.partite || !d.partite.length) {
      box.innerHTML = '<h2 id="nome-viandante">Nessuna partita</h2><p class="nota-grigia">La cronaca non ha ancora partite: avviate il gioco con il cronista acceso, e gli annali si scriveranno da soli.</p>';
      return;
    }
    var giorni = stat('giorni');
    var riga = '<p class="viandante-tempo"><span class="numero">' + esc(durata(s.secondi || 0)) + '</span> di gioco · <span class="numero">' +
      (giorni === null ? '—' : esc(conta(giorni, 'giorno', 'giorni'))) + '</span> in Britannia</p>';
    if (carriera()) {
      box.innerHTML = '<div class="ritratti-carriera">' + d.partite.map(function (p) { return ritrattoAvatar(p, false); }).join('') + '</div>' +
        '<div class="viandante-testo"><h2 id="nome-viandante">Carriera</h2>' +
        '<p class="viandante-sotto"><span class="numero">' + esc(conta(d.partite.length, 'partita', 'partite')) + '</span> · <span class="numero">' +
        esc(conta(s.numero || 0, 'sessione', 'sessioni')) + '</span></p>' + riga + '</div>';
      return;
    }
    var p = d.partite.filter(function (x) { return +x.id === +d.partita; })[0] || { avatar: d.avatar, impronta: d.impronta };
    var k = typeof d.karma === 'number' ? d.karma : null;
    box.innerHTML = ritrattoAvatar(p, true) + '<div class="viandante-testo"><h2 id="nome-viandante">' + esc(d.avatar || p.avatar || 'Avatar') + '</h2>' +
      '<p class="viandante-sotto">' +
      (d.aiuti && d.aiuti.si ? bollo('con aiuti', 'la partita ha avuto un trucco vero: i suoi record non entrano fra quelli di sempre', 'aiuti') : '') +
      (ms(p.inizio) !== null ? ' <span class="spento">dal ' + esc(dataBreve(ms(p.inizio), true)) + '</span>' : '') + '</p>' + riga +
      (k === null ? '<p class="viandante-karma nota-grigia">Karma: non ancora noto.</p>' :
        '<p class="viandante-karma">' + barraKarma(k) + ' <span class="karma-nome">' + esc(fascia(k).nome) + '</span> <span class="numero spento">' + k + '</span></p>') +
      '</div>';
  }

  // --- 1. colpo d'occhio -----------------------------------------------------------------------------------------
  function tesseraOcchio(o) {
    return '<li class="occhio"><div class="occhio-testa">' + U6.tesseraHtml(o.tessera) + '<span class="occhio-nome">' + esc(o.nome) + '</span></div>' +
      '<p class="occhio-cifra">' + o.cifra + '</p><p class="occhio-nota">' + (o.nota || '') + '</p>' + (o.linea || '') + '</li>';
  }
  function disegnaOcchio(corpo) {
    return Promise.all([cubo(['uccisioni', 'pacifici'], { tutto: true }), cadute({ tutto: true })]).then(function (rr) {
      var c = rr[0], cd = rr[1];
      var d = riassunto, s = d.sessioni || {}, t = d.tendenze || {};
      var ore = Math.floor((s.secondi || 0) / 3600), min = Math.floor((s.secondi || 0) % 3600 / 60);
      var nemici;
      if (registroScelto()) {
        // dal registro; nella carriera,
        // piu' le uccisioni stimate delle partite giocate prima del registro
        var r = U6.senzaPacifici(filtra(c.uccisioni, function (x) { return diCompagnia(x.k2); }), c.pacifici);
        var sp = perChiave(r, 'k1'), extra = senzaRegistro('uccisioni_stimate');
        Object.keys((partiteSenzaRegistro().length && d.senza_registro.uccisioni_stimate) || {}).forEach(function (k) { sp[k] = sp[k] || {}; });
        var specie = Object.keys(sp).length, tot = sommaN(r) + extra;
        nemici = { nome: 'Nemici abbattuti', tessera: 554, cifra: valoreSempre('uccisioni', tot, r) + (extra && !haStima(r) ? ' ' + stima() : ''),
          nota: esc(specie ? 'di ' + conta(specie, 'specie', 'specie') : 'dalla compagnia') + (letturaDi('uccisioni') === 'vissuto' ? ', tutto il vissuto' : '') +
            (extra ? esc(', di cui ' + numero(extra) + ' in stima dalle partite di prima del registro') : '') +
            (notaIntera('uccisioni_stimate', tot, true) ? '; ' + notaIntera('uccisioni_stimate', tot, true) : '') };
      } else {
        var u = d.uccisioni_stimate || {}, sp = Object.keys(u).length;
        var ignoti = !sp && stat('uccisioni_stimate') === null;
        nemici = { nome: 'Nemici abbattuti', tessera: 554, cifra: ignoti ? nd() : numero(somma(u)) + ' ' + stima(),
          nota: esc(sp ? 'di ' + conta(sp, 'specie', 'specie') + ', dall\'esperienza' : 'dedotti dall\'esperienza') };
      }
      var morti = cd.avatar, caduti = cd.compagni;
      var voci = [
        { nome: 'Ore di gioco', tessera: 861, cifra: ore ? numero(ore) + ' h' : min + ' min',
          nota: esc((ore ? min + ' min · ' : '') + conta(s.numero || 0, 'sessione', 'sessioni')),
          linea: G.lineaMinima(t.sessioni, { titolo: 'La durata delle ultime sessioni' }) },
        { nome: 'Giorni in Britannia', tessera: 362, cifra: valoreONd(stat('giorni')),
          nota: carriera() ? 'di gioco, sommati sulle partite senza contarli due volte' : 'di gioco, mesi di 28 giorni' },
        nemici
      ];
      if (carriera()) {
        voci.push({ nome: 'Partite', tessera: 623, cifra: numero((d.partite || []).length), nota: 'vive, senza quelle unite' });
        voci.push({ nome: 'Karma più alto', tessera: 592, cifra: valoreONd(stat('karma_max')), nota: stat('karma_max') === null ? '' : esc(fascia(stat('karma_max')).nome) });
      } else {
        var oro = t.oro && t.oro.length ? t.oro[t.oro.length - 1] : null;
        var senzaOro = { prima: 'la serie arriva con un cronista più recente', nessuna: 'nessuna sessione, per ora',
          vecchie: 'le sessioni sono di prima della serie' };
        voci.push({ nome: 'Oro', tessera: 608, cifra: valoreONd(oro),
          nota: oro !== null ? 'monete nella compagnia' : senzaOro[senzaRighe('serie')] || 'il cronista non l\'ha ancora visto',
          linea: G.lineaMinima(t.oro, { titolo: 'L\'oro nel tempo' }) });
        voci.push({ nome: 'Karma', tessera: 592, cifra: valoreONd(d.karma), nota: typeof d.karma === 'number' ? esc(fascia(d.karma).nome) : '',
          linea: G.lineaMinima(t.karma, { titolo: 'Il karma nel tempo' }) });
      }
      // le cadute come nelle Battaglie, nella Compagnia e nella Vita (cadute()): col registro nella lettura delle cadute
      var intera = cd.registro ? notaIntera('morti', cd.avatarVissuto) : '';
      voci.push({ nome: 'Cadute', tessera: 892, cifra: morti === null && caduti === null ? nd() : numero((morti || 0) + (caduti || 0)) + (cd.stima ? ' ' + stima() : ''),
        nota: esc(conta(morti || 0, 'dell\'Avatar', 'dell\'Avatar') + ', ' + conta(caduti || 0, 'di un compagno', 'di compagni')) +
          (cd.evitate ? esc('; ' + conta(cd.evitate, 'evitata', 'evitate') + ' ricaricando') : '') +
          (cd.registro && letturaDi('morti') === 'vissuto' ? ', tutto il vissuto' : '') + (intera ? '; dell\'Avatar ' + intera : '') });
      corpo.innerHTML = '<ul class="colpo-occhio">' + voci.map(tesseraOcchio).join('') + '</ul>';
    });
  }

  // --- 2. la compagnia -------------------------------------------------------------------------------------------
  // la sessione della corona: quella del periodo scelto, se no l'ultima della partita
  function sessioneCorona() {
    if (periodo) return periodo;
    var u = sessioniPartita[sessioniPartita.length - 1];
    return u ? u.id : null;
  }
  function ritrattoPng(n, nome, piccolo) {
    var a = N && N.album[n];
    if (n === 1) return ritrattoAvatar({ avatar: nome, impronta: riassunto.impronta }, !piccolo);
    if (a && a.ritratto) {
      var r = String(a.ritratto_n || n).padStart(3, '0');
      return '<img class="ritratto' + (piccolo ? ' piccolo' : '') + '" src="assets/u6/ritratti/' + r + '.png" width="56" height="64" alt="Ritratto di ' + esc(nome) + '" loading="lazy">';
    }
    return '<span class="ritratto-mancante' + (piccolo ? ' piccolo' : '') + '">' + U6.tesseraHtml(385, 1, nome) + '</span>';
  }
  function disegnaCompagnia(corpo, l) {
    var metriche = ['uccisioni', 'colpi', 'danni_fatti', 'incantesimi', 'pm', 'cadute', 'morti', 'danni_subiti'];
    var corona = !carriera() && conCubo() && sessioneCorona();
    return Promise.all([carriera() ? null : chiedi('serie', { metrica: 'livello' }), carriera() ? null : chiedi('serie', { metrica: 'esperienza' }),
      nomi(), cubo(metriche), corona ? cubo(['uccisioni', 'danni_fatti'], { sessione: corona }) : null, pronteFigure()])
      .then(function (r) {
        var membri = {}, c = r[3];
        var membro = function (id) { return membri[id] = membri[id] || { id: +id, livello: [], esperienza: [] }; };
        (r[0] ? r[0].serie : []).forEach(function (x) { membro(x.chiave).livello.push(x.valore); });
        (r[1] ? r[1].serie : []).forEach(function (x) { membro(x.chiave).esperienza.push(x.valore); });
        ['uccisioni', 'colpi', 'danni_fatti', 'incantesimi', 'pm'].forEach(function (m) {
          (c[m] || []).forEach(function (x) { if (diCompagnia(x.k2) && x.k2 !== '0') membro(x.k2); });
        });
        // il migliore della sessione: piu' uccisioni, a pari merito piu' danni
        var migliore = null;
        if (r[4]) {
          var uc = perChiave(filtra(r[4].uccisioni, function (x) { return diCompagnia(x.k2) && x.k2 !== '0'; }), 'k2');
          var dn = perChiave(filtra(r[4].danni_fatti, function (x) { return diCompagnia(x.k2) && x.k2 !== '0'; }), 'k2');
          var punti = {};
          Object.keys(uc).concat(Object.keys(dn)).forEach(function (k) { punti[k] = [(uc[k] || {}).n || 0, (dn[k] || {}).somma || 0]; });
          Object.keys(punti).forEach(function (k) {
            if (!migliore || punti[k][0] > punti[migliore][0] || (punti[k][0] === punti[migliore][0] && punti[k][1] > punti[migliore][1])) migliore = k;
          });
          if (migliore && !punti[migliore][0] && !punti[migliore][1]) migliore = null;
        }
        var diversi = cifre([{ nome: 'Compagni diversi', tessera: 384, valore: stat('compagni_diversi') === null ? nd() : numero(stat('compagni_diversi')) + '/15',
          nota: 'Avatar escluso' }, { nome: 'La compagnia più grande', tessera: 384, valore: valoreONd(stat('compagni_max')) },
        conCubo() && filtra(c.uccisioni, function (x) { return x.k2 === '0'; }).length ? { nome: 'La nave', tessera: 688,
          valore: numero(sommaN(filtra(c.uccisioni, function (x) { return x.k2 === '0'; }))), nota: 'nemici affondati o abbattuti a cannonate' } : null]);
        var lista = Object.keys(membri).map(function (k) { return membri[k]; }).filter(function (m) { return m.id > 0; })
          .sort(function (a, b) { return a.id - b.id; });
        if (!lista.length) {
          corpo.innerHTML = diversi + (carriera() ? soloPartita('Livelli ed esperienza dei membri') : vuoto({
            prima: 'Livelli ed esperienza dei membri arrivano con la serie di un cronista più recente: per questa partita non c\'è ancora.',
            nessuna: 'Livelli ed esperienza dei membri: nessuna sessione, per ora.',
            vecchie: 'Livelli ed esperienza dei membri si scrivono dalla prossima sessione: quelle di questa partita sono di prima della serie.'
          }[senzaRighe('serie')] || 'Livelli ed esperienza dei membri: il cronista non li ha ancora visti.')) + inArrivo('compagnia');
          return;
        }
        var diMembro = function (m, id) { return filtra(c[m], function (x) { return x.k2 === String(id); }); };
        // Onda 2 (cronista.md, proposta 5): la nemesi di un membro, chi gli ha fatto piu' male. Dai danni subiti
        // (METRICHE.md §3.1: k1 l'origine, k2 la vittima) e dalle sue cadute (k2 chi l'ha abbattuto; per l'Avatar le
        // morti): prima chi lo ha fatto cadere piu' volte, poi chi gli ha tolto piu' punti ferita. Un nemico (una specie,
        // un attore) o una causa (il veleno, il fuoco); mai un altro membro della compagnia (il fuoco amico non e' una
        // nemesi). Sono creature e cose gia' incontrate: lo spoiler non c'entra
        var nemesiDi = function (id) {
          var punti = {}, voce = function (k) { return punti[k] = punti[k] || { danni: 0, cadute: 0 }; };
          filtra(c.danni_subiti, function (x) { return x.k2 === String(id) && x.k1 && !diCompagnia(x.k1); })
            .forEach(function (x) { voce(x.k1).danni += +x.somma || 0; });
          (id === 1 ? c.morti : filtra(c.cadute, function (x) { return x.k1 === String(id); })).forEach(function (x) {
            if (x.k2 && !diCompagnia(x.k2)) voce(x.k2).cadute += +x.n || 0;
          });
          var k = Object.keys(punti).filter(function (k) { return punti[k].danni > 0 || punti[k].cadute > 0; }).sort(function (a, b) {
            return punti[b].cadute - punti[a].cadute || punti[b].danni - punti[a].danni || (a < b ? -1 : 1);
          })[0];
          return k ? { k: k, danni: punti[k].danni, cadute: punti[k].cadute } : null;
        };
        var htmlNemesi = function (x) {
          var m = /^specie:(\d+)$/.exec(x.k), nome = m ? nomeSpecie(+m[1], true) : nomeOrigine(x.k);
          var perche = [x.cadute ? conta(x.cadute, 'caduta', 'cadute') : '', x.danni ? conta(x.danni, 'danno', 'danni') : ''].filter(Boolean).join(', ');
          return '<span class="nemesi">' + (m ? '<span class="specie-tre">' + iconaSpecie(+m[1]) + '</span> ' : '') + esc(U6.maiuscola(nome)) +
            '</span>' + (perche ? ' <span class="spento">· ' + esc(perche) + '</span>' : '');
        };
        corpo.innerHTML = testaRegistro(metriche) + diversi + '<ul class="membri">' + lista.map(function (m) {
          var nome = nomePng(m.id);
          var liv = m.livello.length ? m.livello[m.livello.length - 1] : null, esp = m.esperienza.length ? m.esperienza[m.esperienza.length - 1] : null;
          var righe = [];
          if (liv !== null || esp !== null) {
            righe.push('<p class="membro-valori"><span class="etichetta-gioco">Liv/Esp</span> <span class="numero">' + (liv === null ? '—' : liv) + '/' +
              (esp === null ? '—' : numero(esp)) + '</span></p>');
          }
          if (m.livello.length > 1) righe.push(G.lineaMinima(m.livello, { titolo: 'Il livello di ' + nome + ' nel tempo: da ' + m.livello[0] + ' a ' + liv, larghezza: 40 }));
          if (conCubo()) {
            var uc = diMembro('uccisioni', m.id), sp = perChiave(uc, 'k1'), tre = ordinate(sp).slice(0, 3);
            var colpi = perChiave(diMembro('colpi', m.id), 'k1'), dan = diMembro('danni_fatti', m.id), inc = diMembro('incantesimi', m.id);
            var aSegno = (colpi.colpito || {}).n || 0, sfiorati = (colpi.sfiorato || {}).n || 0, mancati = (colpi.mancato || {}).n || 0;
            var cadute = m.id === 1 ? filtra(c.morti, function () { return true; }) : filtra(c.cadute, function (x) { return x.k1 === String(m.id); });
            var nemesi = periodoNonMisurato() ? null : nemesiDi(m.id);
            righe.push('<dl class="valori-membro">' +
              '<div><dt>Uccisioni</dt><dd><span class="numero">' + valoreDi('uccisioni', sommaN(uc), uc) + '</span>' +
              (tre.length ? ' <span class="specie-membro">' + tre.map(function (k) {
                return '<span class="specie-tre" title="' + esc(nomeSpecie(+k, sp[k].n !== 1) + ': ' + sp[k].n) + '">' + iconaSpecie(+k) +
                  '<span class="numero">' + sp[k].n + '</span><span class="nascosto"> ' + esc(nomeSpecie(+k, sp[k].n !== 1)) + '</span></span>';
              }).join('') + '</span>' : '') + '</dd></div>' +
              '<div><dt>Colpi</dt><dd class="numero">' + (aSegno + sfiorati + mancati ? esc(numero(aSegno) + ' a segno · ' + conta(sfiorati, 'sfiorato', 'sfiorati') + ' · ' + conta(mancati, 'mancato', 'mancati')) +
                ' (' + pc(aSegno, aSegno + sfiorati + mancati) + '%)' : valoreDi('colpi', 0, [])) + '</dd></div>' +
              '<div><dt>Danni</dt><dd class="numero">' + valoreDi('danni_fatti', sommaN(dan, 'somma'), dan) + (maxDi(dan) ? esc(' · il più forte ' + numero(maxDi(dan))) : '') + '</dd></div>' +
              '<div><dt>Magia</dt><dd class="numero">' + valoreDi('incantesimi', sommaN(inc), inc, function (n) { return conta(n, 'incantesimo', 'incantesimi'); }) +
                (sommaN(inc, 'somma') ? esc(' · ' + conta(sommaN(inc, 'somma'), 'punto magia', 'punti magia')) : '') + '</dd></div>' +
              '<div><dt>Cadute</dt><dd class="numero">' + valoreDi(m.id === 1 ? 'morti' : 'cadute', sommaN(cadute), cadute,
                function (n) { return conta(n, 'volta', 'volte'); }) + '</dd></div>' +
              // onda 2: i danni subiti e la nemesi
              '<div><dt>Subiti</dt><dd class="numero">' + valoreDi('danni_subiti', sommaN(diMembro('danni_subiti', m.id), 'somma'),
                diMembro('danni_subiti', m.id), function (n) { return conta(n, 'danno', 'danni'); }) + '</dd></div>' +
              (nemesi ? '<div><dt>Nemesi</dt><dd>' + htmlNemesi(nemesi) + '</dd></div>' : '') +
              '</dl>');
          }
          var re = migliore === String(m.id);
          return '<li class="membro' + (re ? ' migliore' : '') + '">' + ritrattoPng(m.id, nome, true) + '<div class="membro-testo"><h3>' + esc(nome) +
            (re ? ' <span class="sigillo-ankh corona" role="img" aria-label="Il migliore della sessione" title="Il migliore della sessione: più nemici abbattuti"></span>' : '') +
            '</h3>' + righe.join('') + '</div></li>';
        }).join('') + '</ul>' +
          '<p class="nota-grigia">' + (carriera() ? 'Nella carriera i membri sono sommati su tutte le partite' +
            (partiteSenzaRegistro().length ? ': uccisioni, colpi, danni, magia e cadute su quelle col registro degli eventi.' : '.') :
            'Liv/Esp: l\'ultimo valore visto dal cronista; la linea è il livello nel tempo.') +
          (conCubo() ? ' La nemesi è chi ha fatto più male al membro: chi l\'ha fatto cadere più volte e, a pari cadute, chi gli ha tolto più punti ferita.' : '') +
          (migliore ? ' Il sigillo d\'oro va al migliore ' + (periodo ? 'della sessione scelta' : 'dell\'ultima sessione') + ': chi ha abbattuto più nemici.' : '') + '</p>' + inArrivo('compagnia');
      });
  }

  // --- 3. il tempo -----------------------------------------------------------------------------------------------
  // i secondi attivi di ogni sessione, sparsi sui giorni e sulle ore reali (ora locale) in proporzione al tempo
  // che la sessione ha coperto: una sessione dalle 23 alle 2 va per un terzo al giorno dopo
  function spargi(sessioni) {
    var giorni = {}, matrice = [], i;
    for (i = 0; i < 7; i++) matrice.push(new Array(24).fill(0));
    sessioni.forEach(function (s) {
      var a = ms(s.inizio);
      if (a === null) return;
      var att = Math.max(0, s.secondi || 0), b = ms(s.fine);
      if (b === null || b <= a) b = a + att * 1000;
      if (b <= a || !att) return;
      var q = att / ((b - a) / 1000), t = a;
      while (t < b) {
        var d = new Date(t), fineOra = new Date(d.getFullYear(), d.getMonth(), d.getDate(), d.getHours() + 1).getTime();
        var fino = Math.min(b, fineOra), sec = (fino - t) / 1000 * q;
        var k = G.chiaveGiorno(d);
        giorni[k] = (giorni[k] || 0) + sec;
        matrice[(d.getDay() + 6) % 7][d.getHours()] += sec;
        t = fino;
      }
    });
    return { giorni: giorni, matrice: matrice };
  }
  // i giorni reali di fila con almeno una sessione: il massimo
  function fedelta(giorni) {
    var chiavi = Object.keys(giorni).filter(function (k) { return giorni[k] > 0; }).sort(), max = 0, fila = 0, prec = null;
    chiavi.forEach(function (k) {
      var t = Date.parse(k + 'T12:00:00');
      fila = prec !== null && Math.round((t - prec) / 86400000) === 1 ? fila + 1 : 1;
      max = Math.max(max, fila);
      prec = t;
    });
    return max;
  }

  function disegnaTempo(corpo, l) {
    return Promise.all([chiedi('sessioni'), cubo(['salvataggi', 'caricamenti'], { tutto: true })]).then(function (r) {
      var sessioni = r[0].sessioni || [], s = riassunto.sessioni || {}, c = r[1];
      // i fatti del giocare (F5.6): salvataggi, caricamenti, i tratti annullati
      var rami = riassunto.rami || {};
      var extraCar = senzaRegistro('caricamenti');
      var giocare = registroScelto() ? [
        { nome: 'Salvataggi', tessera: 409, valore: valoreSempre('salvataggi', sommaN(c.salvataggi), c.salvataggi),
          nota: (c.salvataggi.length ? esc(conta(sommaN(filtra(c.salvataggi, function (x) { return x.k1 === 'auto'; })), 'automatico', 'automatici')) : '') +
            (partiteSenzaRegistro().length ? (c.salvataggi.length ? ', ' : '') + 'nelle partite col registro' : '') },
        { nome: 'Caricamenti', tessera: 409, valore: valoreSempre('caricamenti', sommaN(c.caricamenti) + extraCar, c.caricamenti),
          nota: extraCar ? esc('di cui ' + numero(extraCar) + ' dai contatori delle partite di prima del registro') : notaIntera('caricamenti', sommaN(c.caricamenti)) },
        { nome: 'Tratti annullati', tessera: 879, valore: numero(rami.abbandonati || 0), nota: 'da un caricamento' },
        { nome: 'Tempo nei tratti annullati', tessera: 861, valore: esc(durata(rami.secondi_abbandonati || 0)), nota: 'resta nelle ore di gioco' }
      ] : [];
      var combattimento = stat('secondi_combattimento');
      if (combattimento !== null) giocare.push({ nome: 'In modo combattimento', tessera: 554, valore: esc(durata(combattimento)), nota: '' });
      if (!sessioni.length) {
        var perche = senzaRighe('sessioni');
        corpo.innerHTML = cifre([
          { nome: 'Ore reali di gioco', tessera: 861, valore: esc(durata(s.secondi || 0)) },
          { nome: 'Sessioni', tessera: 890, valore: numero(s.numero || 0) }
        ].concat(giocare)) + vuoto({
          prima: 'Il calendario, l\'orologio e le sessioni una per una arrivano con la tabella delle sessioni di un cronista più recente.',
          vecchie: 'Il calendario, l\'orologio e le sessioni una per una cominciano dalla prossima sessione: quelle di questa partita sono di prima della tabella delle sessioni.'
        }[perche] || 'Nessuna sessione, per ora: il calendario, l\'orologio e le sessioni una per una si riempiono giocando.');
        return;
      }
      var sp = spargi(sessioni), tot = 0, mg = 0, lunga = null;
      sessioni.forEach(function (x) {
        tot += x.secondi || 0;
        mg += x.minuti_gioco || 0;
        if (!lunga || (x.secondi || 0) > (lunga.secondi || 0)) lunga = x;
      });
      var giorniReali = Object.keys(sp.giorni).length, notte = stat('minuti_notte'), ultima = sessioni[sessioni.length - 1];
      var rapporto = tot > 60 && mg ? mg / (tot / 60) : null;
      var html = cifre([
        { nome: 'Ore reali di gioco', tessera: 861, valore: esc(durata(tot)) },
        { nome: 'Sessioni', tessera: 890, valore: numero(sessioni.length), nota: esc('in media ' + durata(tot / sessioni.length)) },
        { nome: 'La più lunga', tessera: 861, valore: esc(durata(lunga.secondi)), nota: esc(dataBreve(ms(lunga.inizio) || 0, true)) },
        { nome: 'Giorni reali con il gioco', tessera: 362, valore: numero(giorniReali), nota: esc('al più ' + conta(fedelta(sp.giorni), 'giorno', 'giorni') + ' di fila') },
        { nome: 'Il tempo di Britannia', tessera: 363, valore: rapporto ? esc(numero(rapporto) + ' a 1') : nd(),
          nota: rapporto ? esc('un minuto reale, ' + conta(rapporto, 'minuto', 'minuti') + ' di gioco') : '' },
        { nome: 'Ultima sessione', tessera: 890, valore: esc(dataOra(ultima.inizio)), nota: ultima.fine ? '' : 'in corso' },
        { nome: 'Alle tre di notte', tessera: 584, valore: valoreONd(stat('notti_reali')), nota: 'sessioni ancora aperte alle 3, ora di casa' }
      ].concat(giocare));
      if (lettura === 'storia' && rami.secondi_abbandonati) {
        html += '<p class="nota-grigia">Il tempo reale è sempre quello vissuto: ' + esc(durata(rami.secondi_abbandonati)) + ' sono passati in tratti di gioco poi annullati da un caricamento.</p>';
      }
      // il calendario: 53 settimane fino a oggi, o fino all'ultima sessione se e' di piu' di un anno fa
      var righe = Object.keys(sp.giorni).sort().reverse().map(function (k) { return [k.split('-').reverse().join('/'), durata(sp.giorni[k])]; });
      var finoA = ms(ultima.inizio) || Date.now();
      html += G.calendario(sp.giorni, {
        fine: Date.now() - finoA > 360 * 86400000 ? new Date(finoA) : new Date(),
        titolo: 'Il calendario delle sessioni', descrizione: 'Le ultime 53 settimane, una casella per giorno reale, colorata secondo il tempo di gioco (la legenda è sotto).',
        testo: durata, tabella: { intestazioni: ['Giorno', 'Tempo di gioco'], numeriche: [false, true], righe: righe }
      });
      var GIORNI = ['lunedì', 'martedì', 'mercoledì', 'giovedì', 'venerdì', 'sabato', 'domenica'];
      html += G.orologio(sp.matrice, {
        titolo: 'A che ora giocate?', descrizione: 'I giorni della settimana per le ventiquattro ore, con il tempo di gioco di ogni ora.',
        testo: durata, larghezza: l, tabella: {
          intestazioni: ['Giorno'].concat(['0-6', '6-12', '12-18', '18-24']), numeriche: [false, true, true, true, true],
          righe: sp.matrice.map(function (r, g) {
            return [GIORNI[g]].concat([0, 6, 12, 18].map(function (h) { return durata(r.slice(h, h + 6).reduce(function (a, b) { return a + b; }, 0)); }));
          })
        }
      });
      var ultime = sessioni.slice(-60);
      html += G.colonne(ultime.map(function (x) {
        return { nome: U6.dataReale(x.inizio), valore: x.secondi || 0, testo: durata(x.secondi),
          etichetta: dataBreve(ms(x.inizio), true) };
      }), {
        titolo: 'Le sessioni, una per una', descrizione: 'Le ultime sessioni, dalla più vecchia alla più recente: l\'altezza è il tempo di gioco.',
        larghezza: l, altezza: 48, testoMassimo: durata(Math.max.apply(null, ultime.map(function (x) { return x.secondi || 0; }))),
        intestazioni: ['Sessione', 'Tempo di gioco']
      });
      // il tempo di Britannia: di notte all'aperto (dalle 20 alle 6), sotto terra, e il resto
      var sotto = stat('minuti_sotto');
      if (mg > 0 && notte !== null) {
        var resto = Math.max(0, mg - notte - (sotto || 0));
        html += G.barre([
          { nome: 'Notte all\'aperto', valore: notte, testo: tempoDiGioco(notte), tessera: 584 },
          sotto !== null ? { nome: 'Sotto terra', valore: sotto, testo: tempoDiGioco(sotto), tessera: 1134 } : null,
          { nome: 'Il resto', valore: resto, testo: tempoDiGioco(resto), tessera: 361, titolo: 'di giorno, i riposi e la Terra dei Gargoyle' }
        ].filter(Boolean), { titolo: 'Giorno e notte in Britannia', descrizione: 'Il tempo di gioco di notte in superficie (dalle 20 alle 6), sotto terra e il resto: di giorno, i riposi, la Terra dei Gargoyle.',
          larghezza: l, intestazioni: ['Dove e quando', 'Tempo di gioco'] });
      }
      var vecchie = (s.numero || 0) - (s.in_tabella || sessioni.length);
      if (vecchie > 0) {
        html += '<p class="nota-grigia">' + (vecchie === 1 ? 'Un\'altra sessione, di prima della tabella delle sessioni, è' :
          'Altre ' + numero(vecchie) + ' sessioni, di prima della tabella delle sessioni, sono') + ' nei totali della scheda ma non qui.</p>';
      }
      corpo.innerHTML = html;
      var cal = corpo.querySelector('.grafico-calendario .grafico-disegno');
      if (cal) cal.scrollLeft = cal.scrollWidth;
    });
  }

  // --- 4. viaggi -------------------------------------------------------------------------------------------------
  function disegnaViaggi(corpo, l) {
    var metriche = ['veicoli', 'cavalli', 'portali', 'porte', 'chiavi', 'forzieri', 'trappole', 'leve', 'sfere'];
    return Promise.all([chiedi('record'), dato('ingressi'), dato('luoghi'), nomi(), cubo(metriche), pronteFigure()]).then(function (r) {
      var rec = r[0], ingressi = r[1], luoghi = r[2] || [], c = r[4];
      // i passi per mezzo: i contatori del motore (passi_piedi, passi_cavallo... dalla F5.5) o, prima, quelli del cronista
      var mezzo = function (k, ripiego) { var v = stat(k); return v !== null ? v : ripiego; };
      var cavallo = stat('passi_cavallo');
      var mezzi = [
        { nome: 'A piedi', valore: stat('passi') || 0, testo: conta(stat('passi') || 0, 'passo', 'passi'), tessera: 1785 },
        cavallo !== null || conCubo() ? { nome: 'A cavallo', valore: cavallo || 0, testo: cavallo === null ? '—' : conta(cavallo, 'passo', 'passi'),
          icona: iconaSpecie(430) } : null,
        { nome: 'Per mare', valore: mezzo('miglia_mare', 0) || 0, testo: conta(mezzo('miglia_mare', 0) || 0, 'casella', 'caselle'), tessera: 688 },
        { nome: 'In cielo', valore: mezzo('miglia_cielo', 0) || 0, testo: conta(mezzo('miglia_cielo', 0) || 0, 'casella', 'caselle'), tessera: 361 }
      ].filter(Boolean);
      var html = testaRegistro(metriche) + G.barre(mezzi, { titolo: 'Come vi muovete', descrizione: 'Passi a piedi e a cavallo, caselle percorse in nave, scialuppa o zattera e in mongolfiera.', larghezza: l, intestazioni: ['Mezzo', 'Strada'] });
      // i portali: esatti dal registro, se no stimati dai salti
      var portali = perChiave(c.portali, 'k1');
      var portaleCifra = function (tipo, nome, tessera, statN, statD) {
        if (conCubo()) {
          var rr = filtra(c.portali, function (x) { return x.k1 === tipo; });
          var dest = Object.keys(perChiave(rr, 'k2')).length, n = (portali[tipo] || {}).n || 0, extra = senzaRegistro(statN);
          var note = [dest ? esc(conta(dest, 'destinazione', 'destinazioni')) : '', extra ? esc('di cui ' + numero(extra) + ' in stima dalle partite di prima del registro') : '',
            notaIntera(statN, n, true)].filter(Boolean);
          return { nome: nome, tessera: tessera, valore: valoreDi('portali', n + extra, rr) + (extra ? ' ' + stima() : ''), nota: note.join('; ') };
        }
        return { nome: nome, tessera: tessera, valore: valoreONd(stat(statN)),
          nota: (stat(statD) !== null ? esc(conta(stat(statD), 'destinazione', 'destinazioni')) + ' ' : '') + stima() };
      };
      html += cifre([
        { nome: 'Luoghi', tessera: 614, valore: numero(stat('luoghi_visitati') || 0) + '/' + luoghi.length },
        { nome: 'Città', tessera: 678, valore: numero(stat('citta_visitate') || 0) + '/' + CITTA.length },
        { nome: 'Sotterranei', tessera: 630, valore: numero(stat('dungeon_visitati') || 0) + '/' + SOTTERRANEI.length },
        { nome: 'Livelli visti', tessera: 373, valore: numero(stat('livelli_visti') || 0) + '/6' },
        portaleCifra('rosso', 'Portali rossi', 603, 'portali_rossi', 'portali_rossi_distinti'),
        portaleCifra('blu', 'Portali lunari', 605, 'portali_lunari', 'portali_blu_distinti'),
        conCubo() && c.sfere.length ? { nome: 'La Sfera delle Lune', tessera: 605, valore: valoreDi('sfere', sommaN(c.sfere), c.sfere), nota: 'portali rossi aperti' } : null,
        { nome: 'Sotto terra', tessera: 1134, valore: valoreONd(stat('minuti_sotto'), tempoDiGioco), nota: 'di gioco' },
        { nome: 'Naufragi', tessera: 688, valore: valoreONd(stat('naufragi')), nota: 'la nave persa, la zattera' },
        { nome: 'Sotterranei con Shamino', tessera: 630, valore: stat('discese_con_shamino') === null ? nd() : numero(stat('discese_con_shamino')) + '/7',
          nota: 'la guida del ramingo' },
        { nome: 'Al bordo del mondo', tessera: 693, valore: valoreONd(stat('bordo_mondo')) },
        { nome: 'Giri del mondo', tessera: 614, valore: valoreONd(stat('giro_mondo')) }
      ].filter(function (v) { return v && (v.nome !== 'Luoghi' || luoghi.length); }));
      // i mezzi presi: imbarchi per mezzo e montate a cavallo
      if (conCubo()) {
        var imbarchi = perChiave(filtra(c.veicoli, function (x) { return x.k2 === 'sale' || x.k2 === 'gonfia'; }), 'k1');
        var montate = sommaN(filtra(c.cavalli, function (x) { return x.k1 === 'sale'; }));
        var voci = ordinate(imbarchi).map(function (k) {
          return { nome: U6.maiuscola(nomeOgg(+k)), valore: imbarchi[k].n, icona: iconaOgg(+k), testo: conta(imbarchi[k].n, 'volta', 'volte') };
        });
        if (montate) voci.push({ nome: 'Cavallo', valore: montate, icona: iconaSpecie(430), testo: conta(montate, 'volta', 'volte') });
        html += voci.length ? G.barre(voci, { titolo: 'I mezzi presi', descrizione: 'Quante volte siete saliti su ogni mezzo e a cavallo.', larghezza: l,
          intestazioni: ['Mezzo', 'Volte'] }) : '';
        html += serrature(c, l);
      }
      // la profondita' per ingresso (memoria 'profondita' del cronista, nomi da dati/ingressi.json)
      var prof = riassunto.profondita || {}, perId = {};
      (ingressi && ingressi.ingressi || (Array.isArray(ingressi) ? ingressi : [])).forEach(function (x) { if (x && x.id) perId[x.id] = x; });
      var chiavi = Object.keys(prof).filter(function (k) { return prof[k] > 0; });
      if (chiavi.length) {
        html += G.barre(chiavi.sort(function (a, b) { return prof[b] - prof[a]; }).map(function (k) {
          var ing = perId[k] || {}, fondo = +ing.fondo || 0;
          return { nome: ing.nome || U6.maiuscola(k.replace(/_/g, ' ')), valore: prof[k], tessera: 1134,
            testo: 'livello ' + prof[k] + (fondo ? ' su ' + fondo : '') };
        }), { titolo: 'Fin dove siete scesi', descrizione: 'Il livello più profondo raggiunto dopo ogni ingresso, senza risalire: si azzera a ogni caricamento.',
          larghezza: l, massimo: 5, intestazioni: ['Ingresso', 'Livello più profondo'] });
      }
      var migliore = function (k) {
        var lista = carriera() ? rec.sempre : rec.partita;
        return (lista || []).filter(function (x) { return x.record === k; })[0] || null;
      };
      var tr = migliore('traversata'), vo = migliore('volo');
      html += cifre([
        { nome: 'La traversata più lunga', tessera: 688, valore: tr ? esc(conta(tr.valore, 'casella', 'caselle')) : 'ancora nessuna',
          nota: tr ? esc(daA(tr.dettaglio, luoghi) || luogoDelRecord(tr, luoghi)) : '' },
        { nome: 'Il volo più lungo', tessera: 361, valore: vo ? esc(conta(vo.valore, 'casella', 'caselle')) : 'ancora nessuno',
          nota: vo ? esc(daA(vo.dettaglio, luoghi) || luogoDelRecord(vo, luoghi)) : '' }
      ]);
      html += '<div class="calore-box" id="calore-box"></div>' + inArrivo('viaggi');
      corpo.innerHTML = html;
      return disegnaCalore(el('calore-box'), l);
    });
  }
  // porte, chiavi, forzieri, trappole, leve e argani (registro del motore)
  function serrature(c, l) {
    var tutte = ['porte', 'chiavi', 'forzieri', 'trappole', 'leve'];
    if (!tutte.some(function (m) { return c[m].length; })) return '';
    var porte = perChiave(c.porte, 'k1'), chiavi = perChiave(c.chiavi, 'k1'), forzieri = perChiave(c.forzieri, 'k1');
    var grimaldelli = sommaN(filtra(c.chiavi, function (x) { return x.k2 === '63' && x.k1 === 'sbloccata'; }));
    var rotti = sommaN(filtra(c.chiavi, function (x) { return x.k2 === '63' && x.k1 === 'rotta'; }));
    var h = h3('Porte, forzieri e trappole') + cifre([
      { nome: 'Porte aperte', tessera: 575, valore: numero(((porte.aperta || {}).n || 0) + ((porte.sbloccata || {}).n || 0)) + bolliDi('porte', c.porte),
        nota: (porte.sbloccata || {}).n ? esc(numero(porte.sbloccata.n) + ' con la chiave') : '' },
      { nome: 'Porte segrete', tessera: 575, valore: numero((porte.scoperta || {}).n || 0), nota: 'trovate cercando' },
      { nome: 'Serrature scassinate', tessera: 574, valore: numero(grimaldelli), nota: rotti ? esc(conta(rotti, 'grimaldello rotto', 'grimaldelli rotti')) : 'con il grimaldello' },
      { nome: 'Chiavi usate', tessera: 575, valore: numero(sommaN(c.chiavi)) },
      { nome: 'Forzieri aperti', tessera: 619, valore: numero(((forzieri.aperto || {}).n || 0) + ((forzieri.sbloccato || {}).n || 0)) },
      { nome: 'Trappole scattate', tessera: 619, valore: numero(sommaN(c.trappole)) },
      { nome: 'Leve e argani', tessera: 1023, valore: numero(sommaN(c.leve)) }
    ]);
    var tr = perChiave(c.trappole, 'k1');
    if (Object.keys(tr).length) {
      h += G.barre(ordinate(tr).map(function (k) { return { nome: 'Trappola: ' + (TRAPPOLE[k] || k), valore: tr[k].n, testo: conta(tr[k].n, 'volta', 'volte') }; }),
        { titolo: 'Le trappole, per tipo', descrizione: 'Le trappole scattate aprendo o rompendo un contenitore.', larghezza: l, intestazioni: ['Trappola', 'Volte'] });
    }
    return h;
  }
  // Traversata e volo: da dove a dove, se il cronista lo scrive nel dettaglio ('da' e 'a': il nome del luogo, come in
  // luoghi.json, o il nome inglese), come il Diario («al Santuario della Compassione»). '' se il dettaglio non dice nulla
  function luogoDi(nome, luoghi) {
    return (luoghi || []).filter(function (p) { return p.nome === nome || p.en === nome; })[0] || null;
  }
  var DA = [[/^(?:a|ad|in) /, 'da '], [/^(?:al|sul|nel) /, 'dal '], [/^(?:allo|sullo|nello) /, 'dallo '],
    [/^(?:alla|sulla|nella) /, 'dalla '], [/^(?:alle|sulle|nelle|tra le|fra le) /, 'dalle '], [/^(?:ai|sui|nei|tra i|fra i) /, 'dai '],
    [/^(?:agli|sugli|negli|tra gli|fra gli) /, 'dagli '], [/^(?:all|sull|nell)'/, 'dall\'']];
  function partenza(nome, luoghi) {
    var l = luogoDi(nome, luoghi), a = l && l.arrivo || '';
    for (var i = 0; i < DA.length; i++) if (DA[i][0].test(a)) return a.replace(DA[i][0], DA[i][1]);
    return 'da ' + (l ? l.nome : nome);
  }
  function arrivo(nome, luoghi) {
    var l = luogoDi(nome, luoghi);
    return l && l.arrivo || 'a ' + (l ? l.nome : nome);
  }
  function daA(d, luoghi) {
    d = d || {};
    return [typeof d.da === 'string' && d.da ? partenza(d.da, luoghi) : '', typeof d.a === 'string' && d.a ? arrivo(d.a, luoghi) : '']
      .filter(Boolean).join(' ');
  }

  // la piccola mappa di calore: la carta del livello (mondo.png in superficie, 1 pixel per zona di 8x8 caselle;
  // sotto terra la tessera d'insieme della Mappa) e sopra le zone colorate, con le rampe dello strato Calore della Mappa
  var METRICHE = [['presenza', 'Presenza: dove siete stati', 'ambra'], ['mare', 'Per mare', 'mare'],
    ['cielo', 'In cielo', 'mare'], ['cadute', 'Cadute dell\'Avatar e dei compagni', 'fuoco']];
  function disegnaCalore(box, l) {
    var z = sceltaCalore.z, metrica = sceltaCalore.metrica;
    if (!METRICHE.some(function (m) { return m[0] === metrica; })) metrica = 'presenza';
    var rampa = METRICHE.filter(function (m) { return m[0] === metrica; })[0][2];
    var controlli = '<div class="calore-controlli">' +
      '<label class="campo-calore">Livello <select data-calore="z">' + LIVELLI.map(function (n, i) {
        return '<option value="' + i + '"' + (i === z ? ' selected' : '') + '>' + esc(n) + '</option>';
      }).join('') + '</select></label>' +
      '<label class="campo-calore">Che cosa <select data-calore="metrica">' + METRICHE.map(function (m) {
        return '<option value="' + m[0] + '"' + (m[0] === metrica ? ' selected' : '') + '>' + esc(m[1]) + '</option>';
      }).join('') + '</select></label></div>';
    box.innerHTML = '<h3>La mappa di calore</h3>' + controlli + '<div class="calore-disegno"><p class="caricamento" role="status"><span class="ankh-gira" aria-hidden="true"></span> Un momento…</p></div>';
    return chiedi('calore', { z: z, metrica: metrica }).then(function (r) {
      var disegno = box.querySelector('.calore-disegno');
      var celle = r.celle || [];
      if (!celle.length) {
        disegno.innerHTML = vuoto(metrica === 'presenza' && !(riassunto.tabelle || {}).calore ?
          'La mappa di calore arriva con la tabella del calore di un cronista più recente.' : 'Niente da mostrare su questo livello.');
        return;
      }
      var unita = metrica === 'cadute' ? function (v) { return conta(v, 'caduta', 'cadute'); } : durata;
      disegno.innerHTML = cartaDiCalore(celle, r.massimo, z, rampa, l, {
        titolo: 'Calore: ' + METRICHE.filter(function (m) { return m[0] === metrica; })[0][1].split(':')[0].toLowerCase() + ', ' + LIVELLI[z].toLowerCase(),
        unita: unita, intestazione: metrica === 'cadute' ? 'Cadute' : 'Tempo', calore: metrica, segni: metrica === 'cadute'
      });
    });
  }
  // una carta di calore (figura con la tabella delle zone piu' calde e il collegamento alla Mappa): celle [[cx, cy, v]]
  function cartaDiCalore(celle, massimo, z, rampa, l, o) {
    var superficie = z === 0, lato = superficie ? 128 : 32, cella = superficie ? 1 : 8, carta = superficie ? 128 : 256;
    var fondo = superficie ? U6.immagine('mondo') : 'tessere/' + z + '/2/0/0.png';
    var scala = Math.max(1, Math.min(2, Math.floor(l / carta)));
    var img = G.calore(celle, { lato: lato, cella: cella, rampa: rampa, massimo: massimo, retino: !superficie, segni: !!o.segni });
    var ord = celle.slice().sort(function (a, b) { return b[2] - a[2]; }), top = ord[0];
    var cx = top[0] * 8 + 4, cy = top[1] * 8 + 4;
    var righe = ord.slice(0, 30).map(function (c) { return [(c[0] * 8) + '-' + (c[0] * 8 + 7) + ', ' + (c[1] * 8) + '-' + (c[1] * 8 + 7), o.unita(c[2])]; });
    var stile = 'width:calc(' + carta * scala + ' * var(--px));height:calc(' + carta * scala + ' * var(--px))';
    return G.figura({
      titolo: o.titolo,
      descrizione: superficie ? 'Britannia intera: ogni punto colorato è una zona di 8 per 8 caselle.' : 'Il livello intero: ogni quadretto a retino è una zona di 8 per 8 caselle.',
      classe: 'grafico-calore',
      disegno: '<div class="calore-carta" style="' + stile + '"><img src="' + esc(fondo) + '" alt="" style="' + stile + '">' +
        (img ? '<img class="calore-strato" src="' + img + '" alt="" style="' + stile + '">' : '') + '</div>' + G.legendaCalore(rampa),
      tabella: { intestazioni: ['Zona (x, y)', o.intestazione], numeriche: [false, true], righe: righe,
        didascalia: celle.length > 30 ? 'Le 30 zone più calde di ' + numero(celle.length) : '' }
    }) + (o.calore ? '<p class="apri-mappa"><a href="index.php?calore=' + encodeURIComponent(o.calore) + '&amp;partita=' + (carriera() ? 0 : +riassunto.partita) +
      '#' + z + '/4/' + cx + '/' + cy + '">Aprite il calore sulla Mappa</a> <span class="nota-grigia">(nel pannello Mostra, «Calore»)</span></p>' :
      '<p class="apri-mappa"><a href="index.php#' + z + '/4/' + cx + '/' + cy + '">La zona più calda sulla Mappa</a></p>');
  }

  // --- 5. battaglie ----------------------------------------------------------------------------------------------
  function disegnaBattaglie(corpo, l) {
    var metriche = ['uccisioni', 'colpi', 'colpi_arma', 'colpi_255', 'danni_fatti', 'danni_subiti', 'incantesimi', 'comparse', 'png_uccisi', 'pacifici'];
    if (!conCubo()) return disegnaBattaglieStimate(corpo, l);
    return Promise.all([nomi(), cubo(metriche), chiedi('battaglie', { lettura: letturaDi('uccisioni'), sessione: periodo, limite: 2000 }), pronteFigure(),
      cadute()]).then(function (r) {
      var c = r[1], bt = r[2], cd = r[4];
      // onda 3: chi non era un nemico (i pacifici) si conta a parte, non fra i nemici abbattuti
      var pac = filtra(c.pacifici, function (x) { return diCompagnia(x.k2); });
      var uc = U6.senzaPacifici(filtra(c.uccisioni, function (x) { return diCompagnia(x.k2); }), pac), sp = perChiave(uc, 'k1');
      // nella carriera, le uccisioni stimate dall'esperienza delle partite giocate prima del registro, col segno
      var extra = partiteSenzaRegistro().length ? riassunto.senza_registro.uccisioni_stimate || {} : {}, totExtra = somma(extra);
      Object.keys(extra).forEach(function (k) {
        if (!(+extra[k] > 0)) return;
        var x = sp[k] = sp[k] || { n: 0, somma: 0, massimo: null, stima: 0 };
        x.n += +extra[k];
        x.stima = 1;
      });
      var html = testaRegistro(metriche);
      // i nemici abbattuti per specie, con la figura; nel suggerimento chi li ha abbattuti
      if (Object.keys(sp).length) {
        html += G.barre(ordinate(sp).map(function (k) {
          var chiL = perChiave(filtra(uc, function (x) { return x.k1 === k; }), 'k2');
          return { nome: U6.maiuscola(nomeSpecie(+k, sp[k].n !== 1)), valore: sp[k].n, icona: iconaSpecie(+k), dopo: sp[k].stima ? ' ' + stima() : '',
            titolo: ordinate(chiL).map(function (q) { return chi(q) + ' ' + chiL[q].n; }).concat(extra[k] ? ['partite di prima del registro ' + extra[k] + ' (stima)'] : []).join(', ') };
        }), { titolo: 'Nemici abbattuti', descrizione: 'Le uccisioni della compagnia per specie; al passaggio del puntatore, chi le ha abbattute.' +
          (totExtra ? ' Per le partite di prima del registro, le uccisioni stimate dall\'esperienza.' : ''),
          larghezza: l, intestazioni: ['Specie', 'Abbattuti'] });
      } else if (!periodoNonMisurato()) html += vuoto('Nessun nemico abbattuto, per ora.');
      var colpi = filtra(c.colpi, function (x) { return diCompagnia(x.k2); }), es = perChiave(colpi, 'k1');
      var forte = maxDi(filtra(c.colpi_arma, function () { return true; }));
      var totUcc = sommaN(uc) + totExtra;
      html += cifre([
        { nome: 'Nemici abbattuti', tessera: 554, valore: valoreDi('uccisioni', totUcc, uc) + (totExtra && !haStima(uc) ? ' ' + stima() : ''),
          nota: (periodoNonMisurato() ? '' : esc(conta(Object.keys(sp).length, 'specie', 'specie'))) + (totExtra ? esc(', di cui ' + numero(totExtra) + ' in stima dalle partite di prima del registro') : '') +
            (notaIntera('uccisioni_stimate', totUcc, true) ? '; ' + notaIntera('uccisioni_stimate', totUcc, true) : '') },
        { nome: 'Abitanti uccisi', tessera: 402, valore: valoreDi('png_uccisi', sommaN(filtra(c.png_uccisi, function (x) { return diCompagnia(x.k2); })), c.png_uccisi),
          nota: 'persone con un nome e animali delle fattorie' },
        sommaN(pac) ? { nome: 'Uccisi senza motivo', tessera: 402, valore: valoreDi('pacifici', sommaN(pac), pac), nota: 'chi non vi aveva attaccato e non era un nemico' } : null,
        { nome: 'Il colpo più forte', tessera: 554, valore: valoreDi('colpi_arma', forte, c.colpi_arma, function (n) { return conta(n, 'danno', 'danni'); }), nota: 'esclusi i colpi da 255' },
        { nome: 'Colpi da 255', tessera: 559, valore: valoreDi('colpi_255', sommaN(filtra(c.colpi_255, function (x) { return diCompagnia(x.k2); })), c.colpi_255),
          nota: 'la spada di vetro, l\'invulnerabilità dei trucchi' },
        // le cadute come nel colpo d'occhio, nella Compagnia e nella Vita: dal cubo, nella lettura e nel periodo (cadute())
        { nome: 'Cadute dell\'Avatar', tessera: 892, valore: valoreDi('morti', cd.avatar, cd.stima ? [{ stima: 1 }] : []),
          nota: [cd.evitateAvatar ? esc(conta(cd.evitateAvatar, 'evitata ricaricando', 'evitate ricaricando')) : '', notaIntera('morti', cd.avatarVissuto)].filter(Boolean).join('; ') },
        { nome: 'Compagni caduti', tessera: 892, valore: valoreDi('cadute', cd.compagni, cd.stima ? [{ stima: 1 }] : []),
          nota: notaIntera('compagni_caduti', cd.compagniVissuto) },
        { nome: 'Battaglie', tessera: 554, valore: periodoNonMisurato() ? nonMisurato() :
          numero((bt.battaglie || []).length) + (bt.altre ? '+' : '') + ((bt.battaglie || []).some(function (b) { return b.stima; }) ? ' ' + stima() : '') }
      ]);
      // la precisione: l'anello della compagnia, poi per membro e per arma
      if (colpi.length) {
        var tot = sommaN(colpi);
        html += h3('Precisione') + G.anello([
          { nome: 'A segno', valore: (es.colpito || {}).n || 0, classe: 'anello-segno' },
          { nome: 'Sfiorati', valore: (es.sfiorato || {}).n || 0, classe: 'anello-sfiorato' },
          { nome: 'Mancati', valore: (es.mancato || {}).n || 0, classe: 'anello-mancato' }
        ], { titolo: 'I colpi della compagnia', descrizione: conta(tot, 'colpo', 'colpi') + ' contro altri attori: sfiorato è un colpo che l\'armatura ha assorbito tutto.' });
        var perM = {};
        colpi.forEach(function (x) { var m = perM[x.k2] = perM[x.k2] || { colpito: 0, tutti: 0 }; m.tutti += x.n; if (x.k1 === 'colpito') m.colpito += x.n; });
        html += G.barre(Object.keys(perM).sort(function (a, b) { return +a - +b; }).map(function (k) {
          return { nome: chi(k), valore: pc(perM[k].colpito, perM[k].tutti), testo: pc(perM[k].colpito, perM[k].tutti) + '% · ' + perM[k].colpito + '/' + perM[k].tutti };
        }), { titolo: 'A segno, per membro', descrizione: 'La parte dei colpi andati a segno (non sfiorati né mancati).', larghezza: l, massimo: 100, intestazioni: ['Membro', 'A segno'] });
        var perA = {};
        c.colpi_arma.forEach(function (x) { var a = perA[x.k1] = perA[x.k1] || { colpito: 0, tutti: 0, danni: 0 }; a.tutti += x.n; a.danni += +x.somma || 0; if (x.k2 === 'colpito') a.colpito += x.n; });
        var armi = Object.keys(perA).sort(function (a, b) { return perA[b].tutti - perA[a].tutti; }).slice(0, 15);
        if (armi.length) {
          html += G.barre(armi.map(function (k) {
            return { nome: U6.maiuscola(nomeOgg(+k)), valore: pc(perA[k].colpito, perA[k].tutti), icona: iconaOgg(+k),
              testo: pc(perA[k].colpito, perA[k].tutti) + '% · ' + perA[k].colpito + '/' + perA[k].tutti };
          }), { titolo: 'A segno, per arma', descrizione: 'Le armi della compagnia: la parte dei colpi andati a segno (a mani nude, l\'attore stesso).', larghezza: l, massimo: 100,
            intestazioni: ['Arma', 'A segno'] });
        }
      }
      // i danni fatti: per membro e per arma o incantesimo; i danni subiti per causa
      var df = filtra(c.danni_fatti, function (x) { return diCompagnia(x.k2); });
      if (df.length) {
        var dm = perChiave(df, 'k2'), dz = perChiave(df, 'k1');
        html += h3('Danni') + G.barre(ordinate(dm, 'somma').map(function (k) {
          return { nome: chi(k), valore: dm[k].somma, testo: conta(dm[k].somma, 'punto', 'punti') };
        }), { titolo: 'Danni fatti, per membro', descrizione: 'I punti ferita tolti dalla compagnia a chi ne sta fuori.', larghezza: l, intestazioni: ['Membro', 'Danni'] }) +
          G.barre(ordinate(dz, 'somma').slice(0, 15).map(function (k) {
            var arma = /^arma:(\d+)$/.exec(k);
            return { nome: U6.maiuscola(nomeOrigine(k)), valore: dz[k].somma, icona: arma ? iconaOgg(+arma[1]) : (/^inc:/.test(k) ? U6.tesseraHtml(568) : ''), testo: conta(dz[k].somma, 'punto', 'punti') };
          }), { titolo: 'Danni fatti, per arma o incantesimo', descrizione: 'Con che cosa la compagnia ha tolto più punti ferita.', larghezza: l, intestazioni: ['Con che cosa', 'Danni'] });
      }
      var ds = c.danni_subiti;
      if (ds.length) {
        var or = perChiave(ds, 'k1');
        html += G.barre(ordinate(or, 'somma').slice(0, 15).map(function (k) {
          var spe = /^specie:(\d+)$/.exec(k);
          return { nome: U6.maiuscola(diCompagnia(k) ? 'fuoco amico: ' + chi(k) : nomeOrigine(k)), valore: or[k].somma, icona: spe ? iconaSpecie(+spe[1]) : '',
            testo: conta(or[k].somma, 'punto', 'punti'), dopo: or[k].stima ? ' ' + stima() : '' };
        }), { titolo: 'Danni subiti, per causa', descrizione: 'I punti ferita persi dalla compagnia: per specie nemica, per veleno, fuoco, trappole, campi, esplosioni.', larghezza: l,
          intestazioni: ['Causa', 'Danni'] });
      }
      // gli incantesimi nemici subiti e i nemici comparsi
      var nemiciInc = filtra(c.incantesimi, function (x) { return !diCompagnia(x.k2) && x.k2 !== ''; });
      if (nemiciInc.length) {
        var ni = perChiave(nemiciInc, 'k1');
        html += G.barre(ordinate(ni).map(function (k) { return { nome: U6.maiuscola(nomeInc(+k)), valore: ni[k].n, tessera: 568, testo: conta(ni[k].n, 'volta', 'volte') }; }),
          { titolo: 'Incantesimi nemici', descrizione: 'Gli incantesimi lanciati da chi sta fuori dalla compagnia.', larghezza: l, intestazioni: ['Incantesimo', 'Lanci'] });
      }
      if (c.comparse.length) {
        var cp = perChiave(c.comparse, 'k1');
        html += G.barre(ordinate(cp, 'somma').slice(0, 20).map(function (k) {
          return { nome: U6.maiuscola(nomeSpecie(+k, cp[k].somma !== 1)), valore: cp[k].somma, icona: iconaSpecie(+k), testo: numero(cp[k].somma) + ' da ' + conta(cp[k].n, 'uovo', 'uova') };
        }), { titolo: 'Nemici comparsi', descrizione: 'Le creature comparse intorno a voi, per specie.', larghezza: l, intestazioni: ['Specie', 'Creature'] });
      }
      // le battaglie del periodo: in una sessione senza registro non ce ne sono di misurate
      if (periodoNonMisurato()) { corpo.innerHTML = html; return null; }
      html += '<div id="tabella-battaglie" class="tabella-battaglie"></div><div id="mappe-battaglie" class="mappe-battaglie"></div>';
      corpo.innerHTML = html;
      disegnaTabellaBattaglie(bt);
      return disegnaMappeBattaglie(bt, l);
    });
  }
  // senza il cubo (un cronista di prima della F5.6): le uccisioni stimate dalla memoria, come nella F5.2
  function disegnaBattaglieStimate(corpo, l) {
    return nomi().then(function () {
      var u = riassunto.uccisioni_stimate || {}, chiavi = Object.keys(u).filter(function (k) { return u[k] > 0; });
      var html = chiavi.length ? G.barre(chiavi.sort(function (a, b) { return u[b] - u[a]; }).map(function (k) {
        return { nome: U6.maiuscola(nomeSpecie(+k)), valore: u[k], titolo: U6.maiuscola(nomeSpecie(+k)) + ': ' + u[k] + ' (stima)' };
      }), { titolo: 'Nemici abbattuti, in stima', descrizione: 'Dedotti dall\'esperienza guadagnata: solo le specie il cui valore non si confonde con altre.',
        larghezza: l, intestazioni: ['Specie', 'Abbattuti (stima)'] }) : vuoto('Nessun nemico abbattuto fra quelli che si riconoscono dall\'esperienza guadagnata.');
      html += cifre([
        { nome: 'Nemici abbattuti', tessera: 554, valore: !Object.keys(u).length && stat('uccisioni_stimate') === null ? nd() : numero(somma(u)) + ' ' + stima() },
        { nome: 'Specie abbattute', tessera: 694, valore: stat('specie_abbattute') === null ? nd() : numero(stat('specie_abbattute')) + ' ' + stima() },
        { nome: 'Cadute dell\'Avatar', tessera: 892, valore: valoreONd(stat('morti')) },
        { nome: 'Compagni caduti', tessera: 892, valore: valoreONd(stat('compagni_caduti')) },
        { nome: 'Per un soffio', tessera: 592, valore: valoreONd(stat('quasi_morto')), nota: 'l\'Avatar a un passo dalla morte' }
      ]);
      corpo.innerHTML = html + '<p class="nota-grigia">Dove cadete: nei Viaggi, la mappa di calore «Cadute».</p>' + inArrivo('battaglie');
    });
  }
  // La tabella delle battaglie, ordinabile per colonna (i titoli sono pulsanti, aria-sort dice l'ordine). Le prime 50
  // righe, poi «tutte»
  var COLONNE_BATTAGLIE = [
    { k: 'quando', nome: 'Quando', valore: function (b) { return b.reale_inizio || ''; } },
    { k: 'dove', nome: 'Dove', valore: function (b) { return b.luogo || LIVELLI[b.z] || ''; } },
    { k: 'nemici', nome: 'Nemici', numerica: true, valore: function (b) { return somma(b.nemici); } },
    { k: 'uccisi', nome: 'Uccisi', numerica: true, valore: function (b) { return somma(b.uccisi); } },
    { k: 'fatti', nome: 'Danni', lungo: 'Danni fatti', numerica: true, valore: function (b) { return b.danni_fatti; } },
    { k: 'subiti', nome: 'Subiti', lungo: 'Danni subiti', numerica: true, valore: function (b) { return b.danni_subiti; } },
    { k: 'cadute', nome: 'Cadute', numerica: true, valore: function (b) { return b.cadute; } },
    { k: 'durata', nome: 'Durata', numerica: true, valore: function (b) { return (ms(b.reale_fine) || 0) - (ms(b.reale_inizio) || 0); } },
    { k: 'esito', nome: 'Esito', valore: function (b) { return b.esito || ''; } }
  ];
  var ESITI_BATTAGLIA = { vittoria: 'vittoria', sconfitta: 'sconfitta', ritirata: 'ritirata',
    aggressione: 'aggressione' };   // onda 3: la compagnia ha ucciso chi non l'aveva attaccata
  var datiBattaglie = null;
  function disegnaTabellaBattaglie(bt) {
    if (bt) datiBattaglie = bt;
    var box = el('tabella-battaglie'), b = (datiBattaglie && datiBattaglie.battaglie) || [];
    if (!box) return;
    if (!b.length) {
      box.innerHTML = h3('Le battaglie') + vuoto(datiBattaglie && datiBattaglie.tabella ? 'Nessuna battaglia, per ora.' : 'Le battaglie arrivano con un cronista più recente.');
      return;
    }
    var col = COLONNE_BATTAGLIE.filter(function (c) { return c.k === ordineBattaglie.col; })[0] || COLONNE_BATTAGLIE[0];
    var ord = b.slice().sort(function (x, y) {
      var a = col.valore(x), z = col.valore(y), d = col.numerica ? a - z : String(a).localeCompare(String(z));
      return ordineBattaglie.giu ? -d : d;
    });
    var mostrate = tutteBattaglie ? ord : ord.slice(0, 50);
    var testa = COLONNE_BATTAGLIE.map(function (c) {
      var si = c.k === col.k;
      return '<th scope="col"' + (c.numerica ? ' class="numero"' : '') + (si ? ' aria-sort="' + (ordineBattaglie.giu ? 'descending' : 'ascending') + '"' : '') +
        '><button type="button" class="come-link ordina" data-ordina="' + c.k + '"' + (c.lungo ? ' title="' + esc(c.lungo) + '" aria-label="' + esc(c.lungo) + '"' : '') + '>' +
        esc(c.nome) + (si ? (ordineBattaglie.giu ? ' ↓' : ' ↑') : '') + '</button></th>';
    }).join('');
    var righe = mostrate.map(function (x) {
      var dove = esc(x.luogo || LIVELLI[x.z] || '—');
      if (typeof x.x === 'number' && typeof x.y === 'number' && typeof x.z === 'number') dove = '<a href="index.php#' + x.z + '/5/' + x.x + '/' + x.y + '">' + dove + '</a>';
      var dur = Math.max(0, ((ms(x.reale_fine) || 0) - (ms(x.reale_inizio) || 0)) / 1000);
      // il giorno e l'ora reali senza l'anno (con l'anno e la data di Britannia nel suggerimento): la tabella entra nel
      // riquadro della pagina larga
      var t0 = ms(x.reale_inizio), quandoBreve = t0 === null ? '' : dataBreve(t0, false) + ' ' + dataOra(x.reale_inizio).slice(-5);
      return '<tr' + (x.abbandonata ? ' class="abbandonata"' : '') + '><td><span title="' + esc(dataOra(x.reale_inizio) + (x.gioco_inizio ? ', in Britannia ' + giocoEsteso(x.gioco_inizio) : '')) + '">' +
        esc(quandoBreve) + '</span>' +
        (x.abbandonata ? ' ' + bollo('annullata', 'in un tratto poi annullato da un caricamento') : '') + (x.stima ? ' ' + stima() : '') + '</td>' +
        '<td>' + dove + '</td><td class="numero" title="' + esc(nemiciTesto(x.nemici)) + '">' + somma(x.nemici) + '<span class="nascosto"> (' + esc(nemiciTesto(x.nemici)) + ')</span></td>' +
        '<td class="numero" title="' + esc(nemiciTesto(x.uccisi)) + '">' + somma(x.uccisi) + '</td><td class="numero">' + numero(x.danni_fatti) + '</td>' +
        '<td class="numero">' + numero(x.danni_subiti) + '</td><td class="numero">' + numero(x.cadute) + '</td><td class="numero">' + esc(durata(dur)) + '</td>' +
        '<td>' + esc(ESITI_BATTAGLIA[x.esito] || (x.esito ? x.esito : 'in corso')) + '</td></tr>';
    }).join('');
    box.innerHTML = h3('Le battaglie') + '<p class="nota-grigia">Ricostruite dagli eventi: una battaglia comincia con il primo colpo fra la compagnia e qualcuno fuori, e finisce dopo 30 secondi reali senza combattere. ' +
      'Un clic sul titolo di una colonna le ordina.' + (lettura === 'vissuto' ? ' Con tutto il vissuto ci sono anche quelle annullate da un caricamento.' : '') + '</p>' +
      '<div class="scorre"><table class="tabella-scheda tabella-ordinabile"><caption class="nascosto">Le battaglie</caption><thead><tr>' + testa + '</tr></thead><tbody>' + righe + '</tbody></table></div>' +
      (ord.length > mostrate.length ? '<p><button type="button" class="come-link" data-tutte-battaglie>Mostra tutte le ' + numero(ord.length) + ' battaglie</button></p>' : '') +
      (datiBattaglie.altre ? '<p class="nota-grigia">Le più vecchie non sono qui: la tabella si ferma alle ultime 2000.</p>' : '');
  }
  // «dove combattete» (i punti delle battaglie) e «dove cadete» (il calore 'cadute'), sullo stesso livello
  function disegnaMappeBattaglie(bt, l) {
    var box = el('mappe-battaglie');
    if (!box) return null;
    var z = livelloBattaglie;
    var celle = {}, n = 0;
    (bt.battaglie || []).forEach(function (b) {
      if (b.z !== z || typeof b.x !== 'number' || typeof b.y !== 'number') return;
      var k = (b.x >> 3) + ',' + (b.y >> 3);
      celle[k] = (celle[k] || 0) + 1;
      n += 1;
    });
    var lista = Object.keys(celle).map(function (k) { var p = k.split(','); return [+p[0], +p[1], celle[k]]; });
    var max = Math.max.apply(null, lista.map(function (c) { return c[2]; }).concat(1));
    box.innerHTML = h3('Dove combattete, dove cadete') + '<div class="calore-controlli"><label class="campo-calore">Livello <select data-livello-battaglie>' +
      LIVELLI.map(function (nome, i) { return '<option value="' + i + '"' + (i === z ? ' selected' : '') + '>' + esc(nome) + '</option>'; }).join('') +
      '</select></label></div><div class="due-carte"><div class="carta-combatti">' +
      (lista.length ? cartaDiCalore(lista, max, z, 'fuoco', Math.floor(l / 2), { titolo: 'Dove combattete: ' + LIVELLI[z].toLowerCase(),
        unita: function (v) { return conta(v, 'battaglia', 'battaglie'); }, intestazione: 'Battaglie', segni: true }) : vuoto('Nessuna battaglia su questo livello.')) +
      '</div><div class="carta-cadute"><p class="caricamento" role="status"><span class="ankh-gira" aria-hidden="true"></span> Un momento…</p></div></div>';
    return chiedi('calore', { z: z, metrica: 'cadute' }).then(function (r) {
      var c = box.querySelector('.carta-cadute');
      if (!c) return;
      c.innerHTML = (r.celle || []).length ? cartaDiCalore(r.celle, r.massimo, z, 'fuoco', Math.floor(l / 2), { titolo: 'Dove cadete: ' + LIVELLI[z].toLowerCase(),
        unita: function (v) { return conta(v, 'caduta', 'cadute'); }, intestazione: 'Cadute', calore: 'cadute', segni: true }) : vuoto('Nessuna caduta su questo livello.');
    });
  }

  // --- 6. magia --------------------------------------------------------------------------------------------------
  function disegnaMagia(corpo, l) {
    var metriche = ['incantesimi', 'esiti_incantesimi', 'lanci_negati', 'reagenti', 'pm'];
    return Promise.all([nomi(), cubo(metriche), pronteFigure()]).then(function (r) {
      var c = r[1];
      var posseduti = {};
      (riassunto.incantesimi || []).forEach(function (q) { posseduti[q] = true; });
      // i lanci della compagnia per incantesimo
      var miei = filtra(c.incantesimi, function (x) { return diCompagnia(x.k2); });
      var lanci = perChiave(miei, 'k1');
      var massimo = Math.max.apply(null, Object.keys(lanci).map(function (k) { return lanci[k].n; }).concat(1));
      var livello = function (n) { return !n ? 0 : Math.min(4, 1 + Math.floor(3 * Math.log(n) / Math.log(Math.max(2, massimo)))); };
      var totale = 0, avuti = 0, pagine = '';
      for (var cc = 1; cc <= 8; cc++) {
        var voci = (ORDINE_LIBRO[cc] || []).map(function (en, i) {
          var q = (cc - 1) * 16 + i, s = N.inc[q], si = !!posseduti[q], n = (lanci[q] || {}).n || 0;
          totale += 1;
          if (si) avuti += 1;
          var dettaglio = s.nome + (s.formula ? ' (' + s.formula + ')' : '') + (si || n ? '' : ': non ancora nel libro') + (n ? ', ' + conta(n, 'lancio', 'lanci') : '');
          return '<li class="' + (si || n ? 'posseduto' : 'mai') + (n ? ' lanciato' : '') + '" title="' + esc(dettaglio) + '">' +
            '<span class="nome-libro" aria-hidden="true">' + esc(s.breve) + '</span>' + (n ? '<span class="intensita livello-' + livello(n) + '" aria-hidden="true"></span>' : '') +
            '<span class="nascosto">' + esc(dettaglio) + '</span></li>';
        }).join('');
        var nc = (ORDINE_LIBRO[cc] || []).filter(function (x, i) { return posseduti[(cc - 1) * 16 + i]; }).length;
        pagine += '<section class="pagina-libro" aria-label="' + esc(ROMANI[cc] + ' Cerchio: ' + nc + ' su 10') + '"><h4><span class="romano">' + ROMANI[cc] +
          '</span> Cerchio <span class="numero spento">' + nc + '/10</span></h4><ol>' + voci + '</ol></section>';
      }
      var esiti = perChiave(c.esiti_incantesimi, 'k1'), totEsiti = sommaN(c.esiti_incantesimi);
      var html = testaRegistro(metriche) + cifre([
        { nome: 'Incantesimi posseduti', tessera: 568, valore: avuti + '/' + totale, nota: 'almeno una volta con voi' },
        conCubo() ? { nome: 'Lanci della compagnia', tessera: 568, valore: valoreDi('incantesimi', sommaN(miei), miei),
          nota: periodoNonMisurato() ? '' : esc(conta(Object.keys(lanci).length, 'incantesimo diverso', 'incantesimi diversi')) } : null,
        conCubo() ? { nome: 'Riusciti', tessera: 592, valore: totEsiti ? esc(pc((esiti.ok || {}).n || 0, totEsiti) + '%') + bolliDi('esiti_incantesimi', c.esiti_incantesimi) :
          valoreDi('esiti_incantesimi', 0, c.esiti_incantesimi), nota: totEsiti ? esc(numero((esiti.ok || {}).n || 0) + ' su ' + numero(totEsiti)) : '' } : null,
        conCubo() ? { nome: 'Punti magia spesi', tessera: 568, valore: valoreDi('pm', sommaN(filtra(c.pm, function (x) { return diCompagnia(x.k2); }), 'somma'), c.pm) } : null,
        conCubo() ? { nome: 'Lanci negati', tessera: 879, valore: valoreDi('lanci_negati', sommaN(c.lanci_negati), c.lanci_negati) } : null
      ]);
      html += '<div class="libro-annali rotolo"><p class="nota-grigia">Il libro del gioco, un Cerchio per pagina, con i nomi brevi: in inchiostro quelli che avete avuto, sbiaditi gli altri' +
        (conCubo() ? '; il quadretto dopo il nome dice quanto l\'avete lanciato, dal giallo (poco) al bruno (molto)' : '') + '. Il nome intero al passaggio del puntatore.</p>' +
        '<div class="pagine-libro">' + pagine + '</div></div>';
      if (Object.keys(lanci).length) {
        html += G.barre(ordinate(lanci).slice(0, 20).map(function (k) {
          return { nome: N.inc[+k] ? N.inc[+k].nome : 'n. ' + k, valore: lanci[k].n, tessera: 568, testo: conta(lanci[k].n, 'lancio', 'lanci'), dopo: lanci[k].stima ? ' ' + stima() : '' };
        }), { titolo: 'I più lanciati', descrizione: 'Gli incantesimi della compagnia per numero di lanci.', larghezza: l,
          intestazioni: ['Incantesimo', 'Lanci'] });
      }
      if (conCubo()) {
        var rg = perChiave(filtra(c.reagenti, function (x) { return diCompagnia(x.k2); }), 'k1');
        if (Object.keys(rg).length) {
          html += G.barre(REAGENTI.filter(function (o) { return rg[o]; }).sort(function (a, b) { return rg[b].n - rg[a].n; }).map(function (o) {
            return { nome: U6.maiuscola(nomeOgg(o)), valore: rg[o].n, icona: iconaOgg(o), testo: numero(rg[o].n) };
          }), { titolo: 'Reagenti consumati', descrizione: 'Quanti ne sono andati nei lanci della compagnia.', larghezza: l, intestazioni: ['Reagente', 'Consumati'] });
        }
        var pm = perChiave(filtra(c.pm, function (x) { return diCompagnia(x.k2); }), 'k2');
        if (Object.keys(pm).length > 1) {
          html += G.barre(ordinate(pm, 'somma').map(function (k) { return { nome: chi(k), valore: pm[k].somma, testo: conta(pm[k].somma, 'punto', 'punti') }; }),
            { titolo: 'Punti magia, per lanciatore', descrizione: 'I punti magia spesi da ogni membro.', larghezza: l, intestazioni: ['Lanciatore', 'Punti magia'] });
        }
        var ng = perChiave(c.lanci_negati, 'k1');
        if (Object.keys(ng).length) {
          html += G.barre(ordinate(ng).map(function (k) { return { nome: U6.maiuscola(MOTIVI[k] || k.replace(/_/g, ' ')), valore: ng[k].n, testo: conta(ng[k].n, 'volta', 'volte') }; }),
            { titolo: 'Lanci negati, per motivo', descrizione: 'Gli incantesimi che non siete riusciti a lanciare, e perché.', larghezza: l, intestazioni: ['Motivo', 'Volte'] });
        }
        if (Object.keys(esiti).length > 1) {
          html += G.barre(ordinate(esiti).map(function (k) { return { nome: U6.maiuscola(ESITI[k] || k), valore: esiti[k].n }; }),
            { titolo: 'Come sono andati', descrizione: 'Gli esiti dei lanci: riusciti, senza effetto, falliti, bloccati.', larghezza: l, intestazioni: ['Esito', 'Lanci'] });
        }
      }
      corpo.innerHTML = html + inArrivo('magia');
    });
  }

  // --- 7. economia -----------------------------------------------------------------------------------------------
  // l'asse del tempo, comune al karma e all'oro: giorni di gioco o tempo reale
  function sceltaAsse() {
    return '<div class="scelte scelta-asse" role="group" aria-label="Asse del tempo">' +
      '<button type="button" data-asse="gioco" aria-pressed="' + (asse === 'gioco') + '"' + (asse === 'gioco' ? ' class="attivo"' : '') + '>Giorni di gioco</button>' +
      '<button type="button" data-asse="reale" aria-pressed="' + (asse === 'reale') + '"' + (asse === 'reale' ? ' class="attivo"' : '') + '>Tempo reale</button></div>';
  }
  // i punti di una serie sull'asse scelto; nel tempo di gioco un caricamento che torna indietro non fa tornare indietro
  // la linea: resta ferma finche' il tempo non riparte
  function punti(serie) {
    var p = [], max = -Infinity;
    serie.forEach(function (x) {
      var t = asse === 'gioco' ? minutiGioco(x.gioco) : ms(x.reale);
      if (t === null) return;
      if (asse === 'gioco') { t = Math.max(t, max); max = t; }
      p.push({ x: t, y: x.valore, r: x });
    });
    if (asse === 'reale') p.sort(function (a, b) { return a.x - b.x; });
    return p;
  }
  function segniX(p) {
    if (!p.length) return [];
    var a = p[0].x, b = p[p.length - 1].x, anni = asse === 'reale' && new Date(a).getFullYear() !== new Date(b).getFullYear();
    var t = function (x) { return asse === 'gioco' ? dataDiGioco(x) : dataBreve(x, anni); };
    if (b <= a) return [{ x: a, testo: t(a) }];
    return [{ x: a, testo: t(a) }, { x: a + (b - a) / 2, testo: t(a + (b - a) / 2) }, { x: b, testo: t(b) }];
  }
  function righeSerie(serie, f) {
    return serie.slice(-200).reverse().map(function (x) { return [U6.dataReale(x.reale), x.gioco ? giocoEsteso(x.gioco) : '', f(x.valore)]; });
  }

  function disegnaEconomia(corpo, l) {
    var metriche = ['oro_speso', 'oro_ricevuto', 'acquisti', 'vendite', 'oggetti_ricevuti', 'oggetti_dati'];
    var conSessioni = conCubo() && !periodo;
    return Promise.all([chiedi('record'), carriera() ? null : chiedi('serie', { metrica: 'oro' }), nomi(), cubo(metriche),
      conSessioni ? chiedi('conteggi', { metriche: 'oro_speso,oro_ricevuto', lettura: letturaDi('oro_speso'), ambito: 'sessioni' }) : null,
      conSessioni ? chiedi('sessioni') : null, conCubo() ? dato('botteghe') : null,
      // onda 2: l'oro passato di mano nei dialoghi, per i segni sulla curva (inc/api_mappa.php); senza, la curva sola
      !carriera() && registroScelto() ? chiedi('oro_eventi', { lettura: letturaDi('oro_speso') }).catch(function () { return null; }) : null]).then(function (r) {
      var lista = carriera() ? r[0].sempre : r[0].partita, c = r[3];
      var f = (lista || []).filter(function (x) { return x.record === 'forziere'; })[0];
      var serie = r[1] ? r[1].serie : [];
      var ora = serie.length ? serie[serie.length - 1].valore : null;
      var speso = sommaN(c.oro_speso, 'somma'), ricevuto = sommaN(c.oro_ricevuto, 'somma');
      var html = testaRegistro(metriche) + cifre([
        carriera() ? null : { nome: 'Oro adesso', tessera: 608, valore: valoreONd(ora), nota: 'monete nella compagnia' },
        { nome: 'Forziere pieno', tessera: 608, valore: f ? esc(conta(f.valore, 'moneta', 'monete')) : 'ancora nessuno', nota: 'l\'oro più alto posseduto' },
        conCubo() ? { nome: 'Oro speso', tessera: 608, valore: valoreDi('oro_speso', speso, c.oro_speso), nota: 'pagato nei dialoghi' } : null,
        conCubo() ? { nome: 'Oro ricevuto', tessera: 608, valore: valoreDi('oro_ricevuto', ricevuto, c.oro_ricevuto), nota: 'ricompense e vendite' } : null,
        conCubo() ? { nome: 'Acquisti', tessera: 656, valore: valoreDi('acquisti', sommaN(c.acquisti), c.acquisti) } : null,
        conCubo() ? { nome: 'Vendite', tessera: 608, valore: valoreDi('vendite', sommaN(c.vendite), c.vendite) } : null
      ]);
      // il libro mastro dei mercanti: per PNG speso, ricevuto, i pezzi comprati e venduti, il prezzo medio al pezzo
      if (conCubo()) {
        var spPng = perChiave(c.oro_speso, 'k1'), riPng = perChiave(c.oro_ricevuto, 'k1');
        var mercanti = {}, stimati = false;
        Object.keys(spPng).concat(Object.keys(riPng)).concat(c.acquisti.map(function (x) { return x.k1; }), c.vendite.map(function (x) { return x.k1; }))
          .forEach(function (k) { if (k !== '') mercanti[k] = true; });
        var elenco = Object.keys(mercanti).sort(function (a, b) { return ((spPng[b] || {}).somma || 0) - ((spPng[a] || {}).somma || 0) || ((riPng[b] || {}).somma || 0) - ((riPng[a] || {}).somma || 0); });
        // F6.8 (rifinitura della F6.6, _lavoro/f6/botteghe.md §10): il nome di chi ha una bottega in dati/botteghe.json
        // porta al suo listino nel Manuale (manuale.php#nN, il cartiglio del libro «Botteghe»), se il livello di spoiler
        // la lascia vedere. Chi sta nel libro mastro si e' incontrato; una bottega che si scopre con un passo resta senza
        // collegamento finche' il livello non la mostra comunque (U6.Botteghe.vista: Wanda solo con «Tutto»)
        var conBottega = {};
        ((r[6] && Array.isArray(r[6].botteghe)) ? r[6].botteghe : []).forEach(function (b) {
          if (b && b.png != null && U6.Botteghe.vista(b, U6.spoiler(), function () { return true; }, function () { return false; }) !== 'nascosta') conBottega[+b.png] = true;
        });
        var colListino = false;
        var nomeMercante = function (k) {
          if (!conBottega[+k]) return esc(nomePng(+k));
          colListino = true;
          return '<a href="manuale.php#n' + (+k) + '">' + esc(nomePng(+k)) + '</a>';
        };
        // Gli acquisti (e le vendite) di un PNG, per oggetto, con i pezzi: n della metrica e' il numero dei pagamenti e
        // somma le monete (METRICHE.md §3.3), i pezzi sono la quantita' che entra (oggetti_ricevuti) o esce (oggetti_dati)
        // con lo stesso PNG e lo stesso oggetto. Se quell'oggetto e' passato di mano anche fuori da un acquisto (un dono),
        // i pezzi dell'acquisto sono la stessa parte, in proporzione alle volte, e la cifra porta «circa»
        var scambi = function (righe, merce, k) {
          var per = perChiave(filtra(righe, function (x) { return x.k1 === k; }), 'k2');
          var mov = perChiave(filtra(merce, function (x) { return x.k1 === k; }), 'k2');
          var out = { oggetti: [], pezzi: 0, monete: 0, circa: false };
          Object.keys(per).forEach(function (o) {
            var a = per[o], m = mov[o] || { n: 0, somma: 0 };
            var pezzi = m.n > a.n ? Math.max(a.n, Math.round(m.somma * a.n / m.n)) : Math.max(a.n, m.somma);
            var circa = m.n > a.n && m.somma !== m.n;
            out.oggetti.push({ obj: o, pezzi: pezzi, monete: a.somma, circa: circa });
            out.pezzi += pezzi;
            out.monete += a.somma;
            if (circa) { out.circa = true; stimati = true; }
          });
          out.oggetti.sort(function (x, y) { return y.pezzi - x.pezzi || (x.obj < y.obj ? -1 : 1); });
          return out;
        };
        var pezziTesto = function (s) {
          var piu = s.oggetti.length > 1;
          return s.oggetti.map(function (x) {
            return (x.circa ? 'circa ' : '') + numero(x.pezzi) + ' ' + nomeOgg(+x.obj, x.pezzi !== 1) + (piu ? ' a ' + prezzo(x.monete / x.pezzi) : '');
          }).join(', ');
        };
        if (elenco.length) {
          html += h3('Il libro mastro dei mercanti') + '<div class="scorre"><table class="tabella-scheda libro-mastro"><caption class="nascosto">Il libro mastro dei mercanti</caption>' +
            '<thead><tr><th scope="col">Mercante</th><th scope="col" class="numero">Speso</th><th scope="col" class="numero">Ricevuto</th><th scope="col">Comprato</th><th scope="col" class="numero">Prezzo medio al pezzo</th></tr></thead><tbody>' +
            elenco.slice(0, 40).map(function (k) {
              var acq = scambi(c.acquisti, c.oggetti_ricevuti, k), vend = scambi(c.vendite, c.oggetti_dati, k);
              var prezzi = [acq.pezzi ? (acq.circa ? 'circa ' : '') + prezzo(acq.monete / acq.pezzi) : '',
                vend.pezzi ? 'venduto a ' + (vend.circa ? 'circa ' : '') + prezzo(vend.monete / vend.pezzi) : ''].filter(Boolean);
              return '<tr><th scope="row"><div class="mercante">' + ritrattoPng(+k, nomePng(+k), true) + '<span>' + nomeMercante(k) + '</span></div></th>' +
                '<td class="numero">' + numero((spPng[k] || {}).somma || 0) + '</td><td class="numero">' + numero((riPng[k] || {}).somma || 0) + '</td>' +
                '<td>' + esc(pezziTesto(acq) + (vend.oggetti.length ? (acq.oggetti.length ? '; ' : '') + 'venduto: ' + pezziTesto(vend) : '')) + '</td>' +
                '<td class="numero">' + (prezzi.length ? esc(prezzi.join(' · ')) : '—') + '</td></tr>';
            }).join('') + '</tbody></table></div>' +
            '<p class="nota-grigia">Il prezzo medio è per pezzo: le monete degli acquisti divise per i pezzi comprati (e, per le vendite, le monete incassate per i pezzi venduti)' +
            (stimati ? '; «circa» dove lo stesso oggetto è passato di mano anche fuori da un acquisto o da una vendita, e i pezzi sono in proporzione.' : '.') +
            (colListino ? ' Il nome di chi ha una bottega porta al suo listino, nel Manuale.' : '') + '</p>';
        }
      }
      // il bilancio per sessione: ricevuto meno speso
      if (r[4] && r[5]) {
        var per = {};
        ['oro_speso', 'oro_ricevuto'].forEach(function (m, i) {
          (r[4].metriche[m] || []).forEach(function (x) { var p = per[x.sessione] = per[x.sessione] || [0, 0]; p[i] += +x.somma || 0; });
        });
        var date = {};
        (r[5].sessioni || []).forEach(function (s) { date[s.id] = s.inizio; });
        var ids = Object.keys(per).sort(function (a, b) { return +a - +b; }).slice(-30);
        if (ids.length) {
          html += G.divergenti(ids.map(function (k) {
            var net = per[k][1] - per[k][0];
            return { nome: date[k] ? dataOra(date[k]) : 'sessione ' + k, valore: net, testo: (net > 0 ? '+' : '') + numero(net),
              titolo: 'ricevuto ' + numero(per[k][1]) + ', speso ' + numero(per[k][0]) };
          }), { titolo: 'Il bilancio per sessione', descrizione: 'L\'oro ricevuto meno quello speso nei dialoghi, sessione per sessione (le ultime trenta).',
            larghezza: l, intestazioni: ['Sessione', 'Bilancio'] });
        }
      }
      if (carriera()) html += soloPartita('L\'oro nel tempo');
      else if (serie.length) {
        var p = punti(serie), max = Math.max.apply(null, serie.map(function (x) { return x.valore; }));
        var tetto = Math.max(10, Math.ceil(max / 10) * 10);
        // Onda 2 (cronista.md, proposta 6): i segni delle cause sulla linea, come per il karma. L'oro dei dialoghi: chi
        // ha pagato o incassato, e che cosa e' passato di mano nello stesso momento (gli acquisti, le vendite); il segno
        // sta all'oro della serie subito dopo e porta alla riga del diario di quel momento. L'oro trovato o raccolto non
        // passa da un dialogo: li' la linea sale senza segno
        var oe = r[7] && r[7].tabella ? r[7].eventi || [] : [], x0 = p.length ? p[0].x : null, maxX = -Infinity;
        var oroDopo = function (reale) {
          for (var i = 0; i < serie.length; i++) if (String(serie[i].reale) >= String(reale)) return serie[i].valore;
          return serie[serie.length - 1].valore;
        };
        var cose = function (lista) {
          var n = {};
          (lista || []).forEach(function (o) { n[o] = true; });
          return Object.keys(n).map(function (o) { return nomeOgg(+o); });
        };
        var segniOro = oe.map(function (e) {
          var x = asse === 'gioco' ? minutiGioco(e.gioco) : ms(e.reale);
          if (x === null) return null;
          var entrati = cose(e.entrati), usciti = cose(e.usciti);
          var titolo = (e.d > 0 ? '+' : '−') + numero(Math.abs(e.d)) + ': ' + (e.d > 0 ? 'da ' : 'a ') + nomePng(e.png) +
            (entrati.length ? ', comprato: ' + entrati.join(', ') : '') + (usciti.length ? ', venduto: ' + usciti.join(', ') : '') +
            (e.abbandonato ? ' (poi annullato da un caricamento)' : '');
          return { x: x, y: Math.min(tetto, oroDopo(e.reale)), classe: e.d > 0 ? 'guadagno' : 'perdita', titolo: titolo,
            href: e.diario ? 'diario.php#evento=' + e.diario : null, e: e };
        }).filter(Boolean);
        segniOro.forEach(function (s) { maxX = Math.max(maxX, s.x); if (x0 !== null) x0 = Math.min(x0, s.x); });
        var estremi = p.concat(segniOro.map(function (s) { return { x: s.x, y: s.y }; })).sort(function (a, b) { return a.x - b.x; });
        html += sceltaAsse() + G.gradini(p, {
          titolo: 'L\'oro nel tempo', descrizione: (serie.length > 1 ? 'Le monete d\'oro della compagnia, a gradini: cambiano a scatti, con gli acquisti e i ritrovamenti' :
            'Le monete d\'oro della compagnia: l\'oro non è ancora cambiato da quando il cronista l\'ha visto la prima volta') +
            (segniOro.length ? '; i rombi sono l\'oro passato di mano in un dialogo (verde incassato, rosso pagato), con chi e per che cosa: ognuno porta alla riga del diario di quel momento.' : '.'),
          larghezza: l, altezza: 64, minY: 0, maxY: tetto, segniY: [0, Math.round(tetto / 2), tetto], segniX: segniX(estremi), fine: true,
          xMin: x0 !== null ? x0 : undefined, xMax: maxX > (p.length ? p[p.length - 1].x : -Infinity) ? maxX : undefined, segni: segniOro,
          tabella: { intestazioni: ['Quando', 'In Britannia', 'Oro'], numeriche: [false, false, true], righe: righeSerie(serie, numero),
            didascalia: serie.length > 200 ? 'Gli ultimi 200 cambiamenti di ' + numero(serie.length) : '' }
        });
        if (segniOro.length) {
          html += '<details class="segni-karma segni-oro"><summary>' + (segniOro.length === 1 ? 'L\'oro passato di mano in un dialogo' :
            'L\'oro passato di mano nei dialoghi: ' + numero(segniOro.length) + ' volte') + (r[7].altri ? ' (le ultime)' : '') + '</summary>' +
            '<div class="scorre"><table class="tabella-scheda"><thead><tr><th scope="col">Quando</th><th scope="col" class="numero">Oro</th><th scope="col">Con chi, per che cosa</th><th scope="col">Diario</th></tr></thead><tbody>' +
            segniOro.slice().reverse().slice(0, 300).map(function (s) {
              var e = s.e;
              return '<tr' + (e.abbandonato ? ' class="abbandonata"' : '') + '><td>' + esc(dataOra(e.reale)) + (e.gioco ? '<br><span class="spento">' + esc(e.gioco) + '</span>' : '') + '</td>' +
                '<td class="numero">' + (e.d > 0 ? '+' : '−') + esc(numero(Math.abs(e.d))) + '</td><td>' + esc(s.titolo.replace(/^[+−][\d.]+: /, '')) + '</td>' +
                '<td>' + (s.href ? '<a href="' + esc(s.href) + '">la riga</a>' : '') + '</td></tr>';
            }).join('') + '</tbody></table></div></details>';
        }
      } else {
        html += vuoto({
          prima: 'L\'oro nel tempo arriva con la serie di un cronista più recente.',
          nessuna: 'L\'oro nel tempo: nessuna sessione, per ora.',
          vecchie: 'L\'oro nel tempo comincia dalla prossima sessione: quelle di questa partita sono di prima della serie.'
        }[senzaRighe('serie')] || 'L\'oro nel tempo: il cronista non ha ancora visto l\'oro della compagnia.');
      }
      corpo.innerHTML = html + inArrivo('economia');
    });
  }

  // --- 8. sapere -------------------------------------------------------------------------------------------------
  // la prima riga di un testo del gioco, per titolo
  function titoloTesto(t) {
    var r = String(t || '').split('\n').map(function (x) { return x.trim(); }).filter(Boolean)[0] || '';
    return r.length > 60 ? r.slice(0, 57) + '…' : r;
  }
  function disegnaSapere(corpo, l) {
    var metriche = ['dialoghi', 'domande', 'parole', 'letture'];
    return Promise.all([nomi(), cubo(metriche)]).then(function (r) {
      var c = r[1], tutti = [], noti = {}, voci = vociSuDiTe();
      Object.keys(N.png).forEach(function (id) { if (N.png[id] && +id !== 1) tutti.push(+id); });
      tutti.sort(function (a, b) { return a - b; });
      (riassunto.conosciuti || []).forEach(function (n) { if (N.png[n]) noti[n] = true; });
      var conosciuti = tutti.filter(function (n) { return noti[n]; }), mancano = tutti.length - conosciuti.length;
      var tutto = U6.spoiler() >= 2;
      var mostrati = tutto ? tutti : conosciuti;
      var muro = mostrati.map(function (n) {
        var si = !!noti[n], nome = N.png[n], a = N.album[n];
        return '<li class="' + (si ? 'noto' : 'ignoto') + '" title="' + esc(nome + (si ? '' : ': non ancora conosciuto')) + '">' +
          (a && a.ritratto ? '<img src="assets/u6/ritratti/' + String(a.ritratto_n || n).padStart(3, '0') + '.png" width="56" height="64" alt="' + esc(nome + (si ? '' : ', non ancora conosciuto')) + '" loading="lazy">' :
            U6.tesseraHtml(385, 2, nome)) + '</li>';
      }).join('');
      var gargoyle = (riassunto.traguardi || []).indexOf('g_lingua') >= 0;
      var libri = N.libri || {}, totLibri = Object.keys(libri).length || 128;
      var letti = perChiave(c.letture, 'k2'), idLetti = Object.keys(letti).filter(function (k) { return k !== '' && libri[k] !== undefined; });
      var parole = Object.keys(perChiave(c.parole.map(function (x) { return { k1: x.k1 + '/' + x.k2, n: x.n }; }), 'k1')).length;
      var html = testaRegistro(metriche) + cifre([
        { nome: 'Abitanti conosciuti', tessera: 402, valore: conosciuti.length + '/' + tutti.length },
        conCubo() ? { nome: 'Conversazioni', tessera: 402, valore: valoreDi('dialoghi', sommaN(c.dialoghi), c.dialoghi),
          nota: sommaN(c.dialoghi, 'somma') ? esc(durata(sommaN(c.dialoghi, 'somma')) + ' a parlare') : '' } : null,
        conCubo() ? { nome: 'Domande', tessera: 402, valore: valoreDi('domande', sommaN(c.domande), c.domande) } : null,
        conCubo() ? { nome: 'Parole chieste', tessera: 402, valore: valoreDi('parole', sommaN(c.parole), c.parole), nota: parole ? esc(conta(parole, 'parola diversa', 'parole diverse')) : '' } : null,
        conCubo() ? { nome: 'Testi letti', tessera: 690, valore: periodoNonMisurato() ? nonMisurato() : numero(idLetti.length) + '/' + totLibri + bolliDi('letture', c.letture),
          nota: 'libri, pergamene, cartelli, lapidi' } : null,
        { nome: 'Meditazioni ai santuari', tessera: 872, valore: valoreONd(stat('meditazioni')) },
        { nome: 'La lingua gargoyle', tessera: 690, valore: gargoyle ? 'la parlate' : 'non ancora' },
        voci.tutte ? { nome: 'Voci su di voi', tessera: 403, valore: voci.sentite + '/' + voci.tutte,
          nota: 'chi vi ha parlato delle vostre imprese' } : null
      ]);
      // i dieci interlocutori piu' frequenti
      if (conCubo() && c.dialoghi.length) {
        var dg = perChiave(c.dialoghi, 'k1'), pr = perChiave(c.parole, 'k1');
        html += G.barre(ordinate(dg).slice(0, 10).map(function (k) {
          var a = N.album[+k];
          return { nome: nomePng(+k), valore: dg[k].n, tessera: a && a.sprite != null && U6.icone()[a.sprite] ? a.sprite : 402,
            testo: conta(dg[k].n, 'volta', 'volte') + (pr[k] ? ' · ' + conta(pr[k].n, 'parola', 'parole') : ''), titolo: durata(dg[k].somma) + ' di conversazione' };
        }), { titolo: 'Le persone con cui parlate di più', descrizione: 'I dieci interlocutori più frequenti, con le parole chiave chieste a ognuno.', larghezza: l,
          intestazioni: ['Chi', 'Conversazioni'] });
      }
      html += voci.html;
      html += '<h3>Il muro dei ritratti</h3>' + (mostrati.length ? '<ul class="muro-ritratti">' + muro + '</ul>' : vuoto('Nessun abitante conosciuto, per ora.')) +
        (mancano && !tutto ? '<p class="nota-grigia">' + (mancano === 1 ? 'E un altro da conoscere: il suo ritratto si vede, spento,' :
          'E altri ' + mancano + ' da conoscere: i loro ritratti si vedono, spenti,') + ' con lo spoiler «Tutto» ' +
          '<button type="button" class="come-link" data-apri-preferenze aria-haspopup="dialog">(Preferenze)</button>.</p>' : '') +
        (tutto && mancano ? '<p class="nota-grigia">' + (mancano === 1 ? 'Spento, l\'abitante non ancora conosciuto.' : 'Spenti, i ' + mancano + ' abitanti non ancora conosciuti.') + '</p>' : '');
      // i testi letti, ognuno con il suo testo (letto: lo si e' visto)
      if (conCubo() && !periodoNonMisurato()) {
        html += '<h3>I testi letti</h3>' +
          '<p class="nota-grigia">Per luogo, con le collezioni da completare, stanno <a href="biblioteca.php#testi">nella Biblioteca</a>, insieme ai mantra, alle canzoni e alla <a href="biblioteca.php#cronologia">Cronologia di Britannia</a>.</p>';
        if (idLetti.length) {
          html += '<ol class="testi-letti">' + idLetti.sort(function (a, b) { return letti[b].n - letti[a].n || +a - +b; }).map(function (k) {
            return '<li><details><summary><span class="titolo-testo">' + esc(titoloTesto(libri[k])) + '</span> <span class="numero spento">' +
              esc(conta(letti[k].n, 'volta', 'volte')) + '</span></summary><div class="testo-libro">' + esc(libri[k]).replace(/\n/g, '<br>') + '</div></details></li>';
          }).join('') + '</ol>';
        } else html += vuoto('Nessun testo letto, per ora.');
        if (totLibri - idLetti.length > 0) html += '<p class="nota-grigia">' + (totLibri - idLetti.length === 1 ? 'Resta un testo da leggere' : 'Restano ' + (totLibri - idLetti.length) + ' testi da leggere') + ' nel mondo.</p>';
      }
      corpo.innerHTML = html + inArrivo('sapere');
    });
  }

  // F6.2: le voci su di te. Una voce e' un bit «già detto» (R09 e R10 di Anya ne hanno uno: l'una o l'altra); sentita
  // se il cronista ricorda una sua reazione. Con «Nessuno» e «Prudente» si elencano solo le sentite (una reazione non
  // sentita non si mostra prima del suo momento); con «Tutto» anche le altre, spente, col riassunto e senza la battuta
  function vociSuDiTe() {
    var tutte = (N && N.reazioni) || [], dette = {}, chiavi = {}, sentite = {};
    (riassunto.reazioni || []).forEach(function (id) { dette[id] = true; });
    tutte.forEach(function (x) {
      var k = x.npc + '/' + x.bit;
      chiavi[k] = true;
      if (dette[x.id]) sentite[k] = true;
    });
    var n = Object.keys(sentite).length, tot = Object.keys(chiavi).length;
    if (!tot) return { tutte: 0, sentite: 0, html: '' };
    var tutto = U6.spoiler() >= 2;
    var righe = tutte.filter(function (x) { return dette[x.id]; }).map(function (x) {
      return '<li><strong>' + esc(nomePng(x.npc)) + '</strong> vi ha parlato ' + esc(x.argomento) + '.</li>';
    });
    var altre = tutte.filter(function (x) { return !dette[x.id] && !sentite[x.npc + '/' + x.bit]; });
    var html = '<h3>Le voci su di voi</h3>' + (righe.length ? '<ul class="voci-su-di-te">' + righe.join('') + '</ul>' :
      vuoto('Nessuno vi ha ancora parlato delle vostre imprese.'));
    if (altre.length && tutto) {
      // le due reazioni sullo stesso bit (R09 e R10) contano una voce: la seconda subito sotto la prima, come nella
      // scheda dei Personaggi
      var ordinate = [];
      altre.forEach(function (x) {
        if (ordinate.indexOf(x) >= 0) return;
        ordinate.push(x);
        altre.forEach(function (y) { if (y !== x && y.alternativa === x.id && ordinate.indexOf(y) < 0) ordinate.push(y); });
      });
      html += '<p class="nota-grigia">Ancora da sentire:</p><ul class="voci-su-di-te spente">' + ordinate.map(function (x, i) {
        var coppia = x.alternativa && i > 0 && ordinate[i - 1].id === x.alternativa;
        return '<li class="nota-grigia">' + esc(x.riassunto || nomePng(x.npc) + ' vi parlerà ' + x.argomento + '.') +
          (coppia ? ' <span>(in alternativa alla voce sopra: ne sentirete una sola)</span>' : '') + '</li>';
      }).join('') + '</ul>';
    } else if (tot > n) {
      html += '<p class="nota-grigia">' + (tot - n === 1 ? 'Un\'altra voce da sentire: la mostra' : 'Altre ' + (tot - n) + ' voci da sentire: le mostra') +
        ' lo spoiler «Tutto» <button type="button" class="come-link" data-apri-preferenze aria-haspopup="dialog">(Preferenze)</button>.</p>';
    }
    return { tutte: tot, sentite: n, html: html };
  }

  // --- 9. vita ---------------------------------------------------------------------------------------------------
  // le bevute dalla serie dell'alcol (prima del registro, o senza): una ogni volta che l'ebbrezza sale
  function bevuteDaSerie(serie) {
    var n = 0, prec = 0;
    (serie || []).forEach(function (x) { if (x.valore > prec) n += 1; prec = x.valore; });
    return n;
  }
  function disegnaVita(corpo, l) {
    var metriche = ['pasti', 'bevute', 'pozioni', 'veleni', 'cure', 'riposi', 'locande', 'morti', 'resurrezioni', 'usi'];
    // nella carriera col registro, le bevute delle partite giocate prima: dalla loro serie dell'alcol, come nella loro pagina
    var prima = partiteSenzaRegistro();
    return Promise.all([chiedi('record'), carriera() ? null : chiedi('serie', { metrica: 'alcol' }), nomi(), cubo(metriche),
      cadute(), pronteFigure(), Promise.all(prima.map(function (id) { return chiedi('serie', { metrica: 'alcol', partita: id }); }))]).then(function (r) {
      var serie = r[1] ? r[1].serie : [], bevute = bevuteDaSerie(serie), max = null, c = r[3];
      serie.forEach(function (x) { max = Math.max(max || 0, x.valore); });
      var extraBevute = r[6].reduce(function (s, x) { return s + bevuteDaSerie(x.serie); }, 0);
      var lista = carriera() ? r[0].sempre : r[0].partita;
      var rec = function (k) { return (lista || []).filter(function (x) { return x.record === k; })[0] || null; };
      var sb = rec('sbornia'), sf = rec('sul_filo'), hic = rec('hic');
      var riposi = perChiave(c.riposi, 'k1'), cd = r[4];
      var extraRiposi = senzaRegistro('riposi'), extraRes = senzaRegistro('resurrezioni'), res = sommaN(c.resurrezioni);
      // nella carriera, le partite (giocate prima del registro) che il contatore dell'«Hic!» non l'avevano: non misurate
      var senzaHic = carriera() ? ((riassunto.senza_registro || {}).mancanti || {}).hic || [] : [];
      var html = testaRegistro(metriche) + cifre([
        conCubo() ? { nome: 'Pasti', tessera: 656, valore: valoreDi('pasti', sommaN(c.pasti), c.pasti) } : null,
        conCubo() ? { nome: 'Bevute', tessera: 689, valore: valoreDi('bevute', sommaN(c.bevute) + extraBevute, c.bevute),
          nota: extraBevute ? esc('di cui ' + numero(extraBevute) + ' dalle partite di prima del registro, quando l\'ebbrezza sale') : '' } :
          (carriera() ? null : { nome: 'Bevute', tessera: 689, valore: serie.length || senzaRighe('serie') === 'nessuna' ? numero(bevute) : nd(), nota: 'quando l\'ebbrezza sale' }),
        { nome: 'Sbornia massima', tessera: 689, valore: sb ? 'livello ' + numero(sb.valore) : (max > 0 ? 'livello ' + numero(max) : 'nessuna') },
        { nome: '«Hic!»', tessera: 689, valore: stat('hic') !== null ? numero(stat('hic')) : nd(),
          nota: [hic ? esc('al più ' + conta(hic.valore, 'di fila', 'di fila') + ' in una sbornia') : 'inciampi da ubriachi',
            stat('hic') !== null && senzaHic.length ? esc('senza ' + (senzaHic.length === 1 ? 'la partita ' : 'le partite ') +
              elencoNumeri(senzaHic.slice().sort(function (a, b) { return a - b; })) + (senzaHic.length === 1 ? ', che non li contava' : ', che non li contavano')) : ''].filter(Boolean).join('; ') },
        conCubo() ? { nome: 'Bivacchi', tessera: 704, valore: valoreDi('riposi', (riposi.ok || {}).n || 0, c.riposi),
          nota: [(riposi.negato || {}).n ? esc(conta(riposi.negato.n, 'negato', 'negati')) : '',
            extraRiposi ? esc('e ' + conta(extraRiposi, 'riposo', 'riposi') + ' (bivacchi e locande) nelle partite di prima del registro') : '',
            notaIntera('riposi', ((riposi.ok || {}).n || 0) + sommaN(c.locande)) ? 'bivacchi e locande ' + notaIntera('riposi', ((riposi.ok || {}).n || 0) + sommaN(c.locande)) : ''].filter(Boolean).join('; ') } :
          { nome: 'Riposi', tessera: 704, valore: valoreONd(stat('riposi')), nota: 'bivacchi e notti in locanda' },
        conCubo() ? { nome: 'Notti in locanda', tessera: 704, valore: valoreDi('locande', sommaN(c.locande), c.locande) } : null,
        conCubo() ? { nome: 'Pozioni bevute', tessera: tesseraDi(275) || 595, valore: valoreDi('pozioni', sommaN(c.pozioni), c.pozioni) } : null,
        conCubo() ? { nome: 'Avvelenamenti', tessera: 892, valore: valoreDi('veleni', sommaN(c.veleni), c.veleni), nota: c.cure.length ? esc(conta(sommaN(c.cure), 'cura', 'cure')) : '' } : null,
        // le cadute come nel colpo d'occhio, nelle Battaglie e nella Compagnia (cadute())
        { nome: 'Cadute dell\'Avatar', tessera: 892, valore: cd.registro ? valoreDi('morti', cd.avatar, cd.stima ? [{ stima: 1 }] : []) : valoreONd(cd.avatar),
          nota: [cd.evitateAvatar ? esc(conta(cd.evitateAvatar, 'evitata ricaricando', 'evitate ricaricando')) : '', cd.registro ? notaIntera('morti', cd.avatarVissuto) : ''].filter(Boolean).join('; ') },
        conCubo() ? { nome: 'Resurrezioni', tessera: 592, valore: valoreDi('resurrezioni', res + extraRes, c.resurrezioni),
          nota: extraRes ? esc('di cui ' + numero(extraRes) + ' dai contatori delle partite di prima del registro') : notaIntera('resurrezioni', res) } :
          { nome: 'Resurrezioni', tessera: 592, valore: valoreONd(stat('resurrezioni')) },
        { nome: 'Per un soffio', tessera: 592, valore: valoreONd(stat('quasi_morto')), nota: 'l\'Avatar con pochi punti ferita' },
        sf ? { nome: 'Sul filo della spada', tessera: 892, valore: esc(conta(sf.valore, 'punto ferita', 'punti ferita')), nota: 'il meno, senza morire' } : null
      ]);
      if (conCubo()) {
        var pasti = perChiave(c.pasti, 'k1');
        if (Object.keys(pasti).length) {
          html += G.barre(ordinate(pasti).map(function (k) { return { nome: U6.maiuscola(nomeOgg(+k, pasti[k].n !== 1)), valore: pasti[k].n, icona: iconaOgg(+k) }; }),
            { titolo: 'Che cosa mangiate', descrizione: 'I pasti per cibo, al bivacco e a mano.', larghezza: l, intestazioni: ['Cibo', 'Pasti'] });
          var chiMangia = perChiave(c.pasti, 'k2');
          html += G.barre(ordinate(chiMangia).map(function (k) { return { nome: nomePng(+k), valore: chiMangia[k].n }; }),
            { titolo: 'Chi mangia', descrizione: 'I pasti per membro della compagnia.', larghezza: l, intestazioni: ['Membro', 'Pasti'] });
        }
        var bev = perChiave(c.bevute, 'k1');
        if (Object.keys(bev).length) {
          html += G.barre(ordinate(bev).map(function (k) { return { nome: k === '' ? 'Bevande' : U6.maiuscola(nomeOgg(+k)), valore: bev[k].n, icona: k === '' ? U6.tesseraHtml(689) : iconaOgg(+k) }; }),
            { titolo: 'Che cosa bevete', descrizione: 'Vino, idromele e birra.', larghezza: l, intestazioni: ['Bevanda', 'Bevute'] });
        }
        var poz = perChiave(c.pozioni, 'k1');
        if (Object.keys(poz).length) {
          html += G.barre(Object.keys(poz).sort(function (a, b) { return +a - +b; }).map(function (k) {
            return { nome: 'Pozione ' + (POZIONI[+k] || k), valore: poz[k].n, classe: 'pozione-' + k };
          }), { titolo: 'Le pozioni, per colore', descrizione: 'Le pozioni bevute dalla compagnia, nel colore del gioco.', larghezza: l, intestazioni: ['Pozione', 'Bevute'] });
        }
        var vel = perChiave(c.veleni, 'k1');
        if (Object.keys(vel).length) {
          html += G.barre(ordinate(vel).map(function (k) { return { nome: U6.maiuscola(CAUSE[k] || k.replace(/_/g, ' ')), valore: vel[k].n }; }),
            { titolo: 'Avvelenamenti, per causa', descrizione: 'Che cosa ha avvelenato la compagnia.', larghezza: l, intestazioni: ['Causa', 'Volte'] });
        }
        var negati = perChiave(filtra(c.riposi, function (x) { return x.k1 === 'negato'; }), 'k2');
        if (Object.keys(negati).length) {
          html += G.barre(ordinate(negati).map(function (k) { return { nome: U6.maiuscola(MOTIVI[k] || k), valore: negati[k].n }; }),
            { titolo: 'Bivacchi negati, per motivo', descrizione: 'Perché non avete potuto accamparvi.', larghezza: l, intestazioni: ['Motivo', 'Volte'] });
        }
        var res = perChiave(c.resurrezioni, 'k1');
        if (Object.keys(res).length) {
          html += G.barre(ordinate(res).map(function (k) { return { nome: U6.maiuscola(CAUSE[k] || k), valore: res[k].n }; }),
            { titolo: 'Resurrezioni, per causa', descrizione: 'Chi o che cosa vi ha riportato in vita.', larghezza: l, intestazioni: ['Come', 'Volte'] });
        }
        var usi = perChiave(c.usi, 'k1');
        if (Object.keys(usi).length) {
          html += G.barre(ordinate(usi).map(function (k) { return { nome: U6.maiuscola(USI[k] || k.replace(/_/g, ' ')), valore: usi[k].n }; }),
            { titolo: 'Curiosità', descrizione: 'Gli usi curiosi degli oggetti del mondo: pesca, campane, strumenti, fontane, telescopi.', larghezza: l, nomeMax: 22,
              intestazioni: ['Che cosa', 'Volte'] });
        }
      }
      if (serie.length > 1) {
        var p = punti(serie);
        html += G.gradini(p, {
          titolo: 'L\'ebbrezza nel tempo', descrizione: 'Il livello dell\'alcol della compagnia: sale a ogni bevuta e scende da solo.',
          larghezza: l, altezza: 32, minY: 0, maxY: Math.max(4, max || 0), segniY: [0, Math.max(4, max || 0)], segniX: segniX(p), fine: true,
          tabella: { intestazioni: ['Quando', 'In Britannia', 'Alcol'], numeriche: [false, false, true], righe: righeSerie(serie, String) }
        });
      }
      corpo.innerHTML = html + inArrivo('vita');
    });
  }

  // --- 10. karma -------------------------------------------------------------------------------------------------
  // il tempo reale giocato in ogni fascia: fra un cambiamento e il successivo conta solo il tempo dentro le sessioni,
  // in proporzione ai secondi attivi della sessione; senza sessioni, i minuti di gioco
  function tempoInFasce(serie, sessioni) {
    var t = [0, 0, 0, 0, 0], perPartita = {}, ultimo = {};
    serie.forEach(function (x) { (perPartita[x.partita] = perPartita[x.partita] || []).push(x); });
    (riassunto.partite || []).forEach(function (p) { ultimo[p.id] = ms(p.ultimo); });
    var intervalli = (sessioni || []).map(function (s) {
      var a = ms(s.inizio), att = Math.max(0, +s.secondi || 0);
      var b = s.fine ? ms(s.fine) : Math.min(Date.now(), Math.max(a + att * 1000, ultimo[s.partita] || 0));
      if (a === null || b === null || b <= a) return null;
      return [a, b, +s.partita, Math.min(1, att / ((b - a) / 1000))];
    }).filter(Boolean).sort(function (a, b) { return a[0] - b[0]; });
    var unitaReale = intervalli.length > 0;
    Object.keys(perPartita).forEach(function (pk) {
      var righe = perPartita[pk].slice().sort(function (a, b) { return (ms(a.reale) || 0) - (ms(b.reale) || 0); });
      righe.forEach(function (x, i) {
        var f = FASCE.indexOf(fascia(x.valore)), prossimo = righe[i + 1];
        if (unitaReale) {
          var a = ms(x.reale), b = prossimo ? ms(prossimo.reale) : Date.now();
          if (a === null || b === null) return;
          intervalli.forEach(function (s) {
            if (s[2] !== +x.partita) return;
            var da = Math.max(a, s[0]), a2 = Math.min(b, s[1]);
            if (a2 > da) t[f] += (a2 - da) / 1000 * s[3];
          });
        } else if (prossimo) {
          var g1 = minutiGioco(x.gioco), g2 = minutiGioco(prossimo.gioco);
          if (g1 !== null && g2 !== null && g2 > g1) t[f] += g2 - g1;
        }
      });
    });
    return { tempi: t, reale: unitaReale };
  }
  // la causa di una variazione del karma, come si legge accanto al segno
  function causaKarma(e) {
    var c = { furto: 'un furto', guardie: 'guardie allertate', caduto: 'un compagno caduto', specchio: 'uno specchio rotto',
      borseggio: 'un borseggio', dialogo: e.png ? 'parlando con ' + nomePng(e.png) : 'in un dialogo', altro: 'altro' }[e.causa || ''];
    return c || (e.causa ? e.causa.replace(/_/g, ' ') : 'senza causa');
  }
  // Il karma perso e il calo piu' forte. Col registro, dalle variazioni del registro nella lettura
  // scelta e nel periodo, come furti e guardie accanto (api.php karma_eventi, 'perdite': il cubo somma le variazioni col
  // segno per causa e PNG, e un PNG che da' e toglie le compenserebbe); nella carriera, con i contatori delle partite
  // giocate prima del registro. Senza registro, i contatori del cronista: tutto il vissuto, presi dagli stati.
  // Due cifre per cifre()
  function perditeKarma(ke) {
    var p = ke && ke.tabella && ke.perdite;
    if (!conCubo() || !p) {
      // con la storia scelta, si dice che i contatori contano anche i tratti annullati
      var vissuto = conCubo() && letturaDi('karma') === 'storia' ? ', compresi i tratti poi annullati (contatori del cronista)' : '';
      return [{ nome: 'Karma perso', tessera: 879, valore: valoreONd(stat('karma_perso')), nota: 'in tutto' + vissuto },
        { nome: 'Il calo più forte', tessera: 879, valore: valoreONd(stat('karma_calo_max')), nota: 'in un colpo solo' + vissuto }];
    }
    if (periodoNonMisurato()) {
      return [{ nome: 'Karma perso', tessera: 879, valore: nonMisurato(), nota: 'in tutto' }, { nome: 'Il calo più forte', tessera: 879, valore: nonMisurato(), nota: 'in un colpo solo' }];
    }
    var l = letturaDi('karma');
    var di = function (lett) {
      var x = p[lett] || {};
      if (periodo) x = (x.sessioni || {})[periodo] || {};
      return { perso: +x.perso || 0, calo: +x.calo || 0 };
    };
    var qui = di(l), vissuto2 = di('vissuto');
    var extra = senzaRegistro('karma_perso');
    var caloPrima = partiteSenzaRegistro().length ? +((riassunto.senza_registro.massimi || {}).karma_calo_max) || 0 : 0;
    var perso = qui.perso + extra, calo = Math.max(qui.calo, caloPrima);
    var annullati = l === 'storia' ? vissuto2.perso - qui.perso : 0;
    return [{ nome: 'Karma perso', tessera: 879, valore: esc(numero(perso)),
      nota: ['in tutto', extra ? esc('di cui ' + numero(extra) + ' dai contatori delle partite di prima del registro') : '',
        annullati > 0 ? esc(conta(annullati, 'punto perso', 'punti persi') + ' nei tratti poi annullati da un caricamento') : '',
        periodo ? '' : notaIntera('karma_perso', vissuto2.perso)].filter(Boolean).join('; ') },
      { nome: 'Il calo più forte', tessera: 879, valore: calo > 0 ? esc(numero(calo)) : 'nessuno',
        nota: [calo > 0 ? 'in un colpo solo' : '', caloPrima > qui.calo ? 'in una partita di prima del registro' : '',
          l === 'storia' && vissuto2.calo > calo ? esc(numero(vissuto2.calo) + ' in un tratto poi annullato da un caricamento') : ''].filter(Boolean).join('; ') }];
  }
  function disegnaKarma(corpo, l) {
    var metriche = ['karma', 'furti', 'arresti', 'guardie'];
    return Promise.all([chiedi('serie', { metrica: 'karma' }), chiedi('sessioni'), chiedi('record'), nomi(), cubo(metriche),
      registroScelto() ? chiedi('karma_eventi', { lettura: letturaDi('karma') }) : null, dato('luoghi')]).then(function (r) {
      var serie = r[0].serie || [], lista = carriera() ? r[2].sempre : r[2].partita, c = r[4], ke = r[5], luoghi = r[6] || [];
      var rec = function (k) { return (lista || []).filter(function (x) { return x.record === k; })[0] || null; };
      var lc = rec('luce_costante'), ri = rec('risalita');
      var k = carriera() ? null : riassunto.karma;
      var furti = perChiave(c.furti, 'k1');
      var html = testaRegistro(metriche) + cifre([
        carriera() ? null : { nome: 'Karma adesso', tessera: 592, valore: k === null || k === undefined ? nd() : esc(k), nota: k === null || k === undefined ? '' : esc(fascia(k).nome) },
        { nome: 'Karma più alto', tessera: 592, valore: valoreONd(stat('karma_max')) }].concat(perditeKarma(ke), [
        { nome: 'Luce costante', tessera: 592, valore: lc ? esc(tempoDiGioco(lc.valore)) : 'ancora nessuna', nota: 'karma a 99 senza interruzioni' },
        { nome: 'Risalita', tessera: 879, valore: ri ? esc(tempoDiGioco(ri.valore)) : 'ancora nessuna', nota: 'dalla fascia più bassa alla più alta' },
        conCubo() ? { nome: 'Furti', tessera: 575, valore: valoreDi('furti', sommaN(c.furti), c.furti), nota: (furti.colto || {}).n ? esc(conta(furti.colto.n, 'colto', 'colti') + ' sul fatto') : '' } : null,
        conCubo() ? { nome: 'Guardie allertate', tessera: 879, valore: valoreDi('guardie', sommaN(c.guardie), c.guardie) } : null,
        conCubo() ? { nome: 'Arresti', tessera: 879, valore: valoreDi('arresti', sommaN(c.arresti), c.arresti) } : null
      ]));
      if (!serie.length) {
        corpo.innerHTML = html + vuoto({
          prima: 'Il karma nel tempo arriva con la serie di un cronista più recente.',
          nessuna: 'Il karma nel tempo: nessuna sessione, per ora.',
          vecchie: 'Il karma nel tempo comincia dalla prossima sessione: quelle ' + (carriera() ? 'delle partite' : 'di questa partita') + ' sono di prima della serie.'
        }[senzaRighe('serie')] || 'Il karma nel tempo: il cronista non l\'ha ancora visto.') + inArrivo('karma');
        return;
      }
      if (!carriera()) {
        var p = punti(serie);
        // i segni delle cause sulla linea: alla x dell'evento e al karma che ne e' uscito; ognuno porta alla riga del diario
        var eventi = (ke && ke.eventi || []).filter(function (e) { return e.d; });
        var x0 = p.length ? p[0].x : null, maxX = -Infinity;
        var segni = eventi.map(function (e) {
          var x = asse === 'gioco' ? minutiGioco(e.gioco) : ms(e.reale);
          if (x === null) return null;
          var dove = typeof e.x === 'number' ? zona(luoghi, e.x, e.y, e.z) : null;
          var titolo = (e.d > 0 ? '+' : '−') + Math.abs(e.d) + ': ' + causaKarma(e) + (dove ? ' ' + (dove.arrivo || 'presso ' + dove.nome) : '') +
            (e.abbandonato ? ' (poi annullato da un caricamento)' : '');
          return { x: x, y: typeof e.k === 'number' ? e.k : 50, classe: e.d > 0 ? 'guadagno' : 'perdita', titolo: titolo,
            href: e.diario ? 'diario.php#evento=' + e.diario : null, e: e };
        }).filter(Boolean);
        // i segni fuori dalla linea (prima del primo campione, dopo l'ultimo) la allargano: l'asse comprende anche loro
        segni.forEach(function (s) { maxX = Math.max(maxX, s.x); if (x0 !== null) x0 = Math.min(x0, s.x); });
        var estremi = p.concat(segni.map(function (s) { return { x: s.x, y: s.y }; })).sort(function (a, b) { return a.x - b.x; });
        html += sceltaAsse() + G.gradini(p, {
          titolo: 'Il karma nel tempo', descrizione: 'Da 0 a 99, a gradini sulle cinque fasce (i colori della barra del karma del gioco, a sinistra)' +
            (segni.length ? '; i rombi sono le variazioni con la loro causa (verde un guadagno, rosso una perdita): ognuno porta alla riga del diario di quel momento.' : '.'),
          larghezza: l, altezza: 100, minY: 0, maxY: 99, segniY: [0, 20, 40, 60, 80, 99], segniX: segniX(estremi), fine: true,
          xMin: x0 !== null ? x0 : undefined, xMax: maxX > (p.length ? p[p.length - 1].x : -Infinity) ? maxX : undefined,
          bande: FASCE.map(function (f) { return { da: f.da, a: f.a, classe: f.classe, nome: f.nome }; }), segni: segni,
          tabella: { intestazioni: ['Quando', 'In Britannia', 'Karma'], numeriche: [false, false, true], righe: righeSerie(serie, String),
            didascalia: serie.length > 200 ? 'Gli ultimi 200 cambiamenti di ' + numero(serie.length) : '' }
        });
        if (segni.length) {
          html += '<details class="segni-karma"><summary>' + (segni.length === 1 ? 'La variazione con la causa' : 'Le ' + numero(segni.length) + ' variazioni con la causa') +
            (ke.altri ? ' (le ultime)' : '') + '</summary>' +
            '<div class="scorre"><table class="tabella-scheda"><thead><tr><th scope="col">Quando</th><th scope="col" class="numero">Variazione</th><th scope="col">Perché</th><th scope="col">Diario</th></tr></thead><tbody>' +
            segni.slice().reverse().slice(0, 300).map(function (s) {
              var e = s.e;
              return '<tr' + (e.abbandonato ? ' class="abbandonata"' : '') + '><td>' + esc(dataOra(e.reale)) + (e.gioco ? '<br><span class="spento">' + esc(e.gioco) + '</span>' : '') + '</td>' +
                '<td class="numero">' + (e.d > 0 ? '+' : '−') + Math.abs(e.d) + '</td><td>' + esc(s.titolo.replace(/^[+−]\d+: /, '')) + '</td>' +
                '<td>' + (s.href ? '<a href="' + esc(s.href) + '">la riga</a>' : '') + '</td></tr>';
            }).join('') + '</tbody></table></div></details>';
        }
      } else html += soloPartita('La linea del karma');
      // guadagni e perdite per causa
      if (conCubo() && c.karma.length) {
        var kc = perChiave(c.karma, 'k1');
        html += G.divergenti(Object.keys(kc).sort(function (a, b) { return kc[a].somma - kc[b].somma; }).map(function (k) {
          return { nome: U6.maiuscola(CAUSE[k] || k), valore: kc[k].somma, testo: (kc[k].somma > 0 ? '+' : '') + numero(kc[k].somma), titolo: conta(kc[k].n, 'volta', 'volte') };
        }), { titolo: 'Guadagni e perdite, per causa', descrizione: 'Il karma guadagnato (a destra) e perso (a sinistra) per causa, anche oltre il tetto di 99.',
          larghezza: l, intestazioni: ['Causa', 'Karma'] });
      }
      var tf = tempoInFasce(serie, r[1].sessioni);
      var fmt = tf.reale ? durata : tempoDiGioco;
      html += G.barre(FASCE.map(function (f, i) {
        return { nome: f.nome, valore: tf.tempi[i], testo: tf.tempi[i] > 0 ? fmt(tf.tempi[i]) : 'mai', classe: f.classe };
      }), { titolo: 'Il tempo in ciascuna fascia', descrizione: tf.reale ? 'Il tempo reale di gioco passato in ogni fascia, senza le pause.' :
        'Il tempo di gioco passato in ogni fascia.', larghezza: l, nomeMax: 20, intestazioni: ['Fascia', 'Tempo'] });
      corpo.innerHTML = html + inArrivo('karma');
    });
  }

  // --- 11. bestiario ---------------------------------------------------------------------------------------------
  function disegnaBestiario(corpo, l) {
    var metriche = ['comparse', 'uccisioni', 'morti', 'cadute', 'danni_subiti'];
    if (periodoNonMisurato()) {
      corpo.innerHTML = testaRegistro(metriche);
      return null;
    }
    if (!conCubo()) {
      corpo.innerHTML = '<p>Il bestiario personale, una scheda per specie con la sua figura, ' + (cronacaConCubo() ? 'viene dal registro degli eventi: ' +
          (carriera() ? 'le partite della carriera sono state giocate' : 'questa partita è stata giocata') + ' prima del registro, e comincerà dalla prossima sessione' : MOTORE) +
          '. Una specie mai incontrata resterà una sagoma con il punto di domanda.</p>' +
          '<p class="nota-grigia">Intanto, le uccisioni stimate dall\'esperienza sono nelle Battaglie.</p>' + inArrivo('bestiario');
      return null;
    }
    return Promise.all([nomi(), cubo(metriche), chiedi('bestiario', { lettura: letturaDi('uccisioni') }), pronteFigure(), dato('luoghi')]).then(function (r) {
      var c = r[1], bs = r[2].specie || {}, luoghi = r[4] || [];
      var tutte = (N.bestiario || []).filter(function (b) { return b && b.obj != null; });
      if (!tutte.length) {
        corpo.innerHTML = vuoto('Manca il bestiario del sito (dati/bestiario.json): si rifà con mappa/strumenti/genera_bestiario.py.');
        return;
      }
      var uc = perChiave(filtra(c.uccisioni, function (x) { return diCompagnia(x.k2); }), 'k1');
      var cp = perChiave(c.comparse, 'k1');
      var killer = {};
      c.morti.concat(c.cadute).forEach(function (x) { var m = /^specie:(\d+)$/.exec(x.k2); if (m) killer[m[1]] = (killer[m[1]] || 0) + x.n; });
      var danni = {};
      c.danni_subiti.forEach(function (x) { var m = /^specie:(\d+)$/.exec(x.k1); if (m) danni[m[1]] = (danni[m[1]] || 0) + (+x.somma || 0); });
      var tutto = U6.spoiler() >= 2;
      var schede = tutte.map(function (b) {
        var k = String(b.obj), u = uc[k] || null, info = bs[k] || null;
        var vista = !!(u || cp[k] || killer[k] || danni[k] || info);
        return { b: b, k: k, vista: vista, uccise: u ? u.n : 0, stima: u && u.stima, comparse: cp[k] ? cp[k].somma : 0, uova: cp[k] ? cp[k].n : 0,
          killer: killer[k] || 0, danni: danni[k] || 0, info: info };
      }).filter(function (s) { return s.vista || !s.b.persona; });
      var viste = schede.filter(function (s) { return s.vista; }), mai = schede.filter(function (s) { return !s.vista; });
      // le specie si contano su un totale fisso, le creature (le specie non umane, che hanno sagome e uova); i tipi umani
      // (guardie, contadini...) entrano nelle schede quando li si incontra e si contano a parte
      var creature = tutte.filter(function (b) { return !b.persona; }), umani = tutte.length - creature.length;
      var visteCreature = viste.filter(function (s) { return !s.b.persona; }).length, visteUmane = viste.length - visteCreature;
      viste.sort(function (a, b) { return b.uccise - a.uccise || b.comparse - a.comparse || (a.b.nome < b.b.nome ? -1 : 1); });
      mai.sort(function (a, b) { return a.b.obj - b.b.obj; });
      var compendio = function (b) {
        var i = b.compendio;
        if (typeof i === 'string') i = (N.creature || []).map(function (x) { return x.nome_en; }).indexOf(i);
        return typeof i === 'number' && i >= 0 ? '<a class="al-compendio" href="manuale.php#b' + i + '">Nel Compendio</a>' : '';
      };
      // la prima e l'ultima volta: il giorno reale e il luogo (o il livello), la data di gioco nel suggerimento; il
      // collegamento porta al punto sulla Mappa
      var quando = function (q) {
        if (!q) return '';
        var dove = typeof q.x === 'number' ? zona(luoghi, q.x, q.y, q.z) : null;
        var t = ms(q.reale), testo = (t !== null ? dataBreve(t, true) : '') + ' · ' + (dove ? dove.nome : LIVELLI[q.z] || '');
        var titolo = dataOra(q.reale) + (q.gioco ? ', in Britannia ' + giocoEsteso(q.gioco) : '');
        return typeof q.x === 'number' ? '<a href="index.php#' + q.z + '/5/' + q.x + '/' + q.y + '" title="' + esc(titolo) + '">' + esc(testo) + '</a>' :
          '<span title="' + esc(titolo) + '">' + esc(testo) + '</span>';
      };
      var scheda = function (s) {
        var b = s.b, f = figuraDi(b.obj, !s.vista);
        var nome = s.vista || tutto ? U6.maiuscola(b.nome) : '???';
        // a 2x le figure fino a due tessere per due, le piu' grandi (il drago, l'idra) a 1x: la cornice resta di 64
        var figura = f ? imgFigura(f, f.w > 32 || f.h > 32 ? 1 : 2, s.vista || tutto ? nome : 'Specie mai incontrata', 'figura-bestia') : U6.tesseraHtml(694, 2);
        if (!s.vista) {
          return '<li class="bestia mai"><div class="figura-box sagoma">' + figura + '<span class="punto-domanda" aria-hidden="true">?</span></div>' +
            '<h3>' + esc(nome) + '</h3><p class="nota-grigia">Mai incontrata.</p></li>';
        }
        var armi = s.info && s.info.armi ? s.info.armi : {};
        var conChe = Object.keys(armi).slice(0, 3).map(function (m) { return nomeOrigine(m) + ' ' + armi[m]; }).join(', ');
        var chiL = perChiave(filtra(c.uccisioni, function (x) { return x.k1 === s.k && diCompagnia(x.k2); }), 'k2');
        var daChi = ordinate(chiL).slice(0, 3).map(function (q) { return chi(q) + ' ' + chiL[q].n; }).join(', ');
        return '<li class="bestia"><div class="figura-box">' + figura + '</div><h3>' + esc(nome) + '</h3><dl class="valori-bestia">' +
          '<div><dt>Comparse</dt><dd class="numero">' + (s.comparse ? esc(numero(s.comparse) + ' da ' + conta(s.uova, 'uovo', 'uova')) : '0') + '</dd></div>' +
          '<div><dt>Abbattute</dt><dd class="numero">' + numero(s.uccise) + (s.stima ? ' ' + stima() : '') + '</dd></div>' +
          (daChi ? '<div><dt>Da chi</dt><dd>' + esc(daChi) + '</dd></div>' : '') +
          (conChe ? '<div><dt>Con che cosa</dt><dd>' + esc(conChe) + '</dd></div>' : '') +
          '<div><dt>Vi ha ucciso</dt><dd class="numero">' + esc(conta(s.killer, 'volta', 'volte')) + '</dd></div>' +
          '<div><dt>Danni a voi</dt><dd class="numero">' + esc(conta(s.danni, 'punto', 'punti')) + '</dd></div>' +
          (s.info && s.info.prima ? '<div><dt>La prima volta</dt><dd>' + quando(s.info.prima) + '</dd></div>' : '') +
          (s.info && s.info.ultima && s.info.ultima.reale !== (s.info.prima || {}).reale ? '<div><dt>L\'ultima</dt><dd>' + quando(s.info.ultima) + '</dd></div>' : '') +
          '</dl>' + (b.valori ? '<p class="valori-gioco">' + [['FOR:', b.valori.forza], ['DES:', b.valori.destrezza], ['INT:', b.valori.intelligenza],
            ['Salute', b.valori.pf], ['Esp', b.valori.esperienza]].map(function (v) {
              return '<span class="coppia"><span class="etichetta-gioco">' + v[0] + '</span> ' + esc(v[1]) + '</span>';
            }).join(' ') + '</p>' : '') +
          compendio(b) + '</li>';
      };
      // le creature del Compendio incontrate: le voci diverse (i due gargoyle sono una voce sola)
      var vociCompendio = {}, vociViste = {};
      tutte.forEach(function (b) { if (typeof b.compendio === 'number') vociCompendio[b.compendio] = true; });
      viste.forEach(function (s) { if (typeof s.b.compendio === 'number') vociViste[s.b.compendio] = true; });
      corpo.innerHTML = testaRegistro(metriche) + cifre([
        { nome: 'Specie incontrate', tessera: 694, valore: visteCreature + '/' + creature.length, nota: 'creature, senza i tipi umani' },
        umani ? { nome: 'Tipi umani incontrati', tessera: 402, valore: visteUmane + '/' + umani, nota: 'guardie, contadini, guerrieri…' } : null,
        { nome: 'Del Compendio', tessera: 570, valore: Object.keys(vociViste).length + '/' + (N.creature.length || Object.keys(vociCompendio).length) },
        { nome: 'Specie abbattute', tessera: 554, valore: numero(viste.filter(function (s) { return s.uccise; }).length) + (viste.some(function (s) { return s.stima; }) ? ' ' + stima() : '') }
      ]) + '<p class="nota-grigia">Una scheda per specie: le comparse, le uccisioni della compagnia (da chi e con che cosa), le volte che la specie vi ha ucciso, i danni, la prima e l\'ultima volta. ' +
        (tutto ? 'Con lo spoiler «Tutto» le specie mai incontrate hanno anche il nome.' : 'Le specie mai incontrate sono sagome con il punto di domanda (lo spoiler si sceglie nelle Preferenze).') + '</p>' +
        '<ul class="bestiario">' + viste.map(scheda).join('') + mai.map(scheda).join('') + '</ul>';
    });
  }

  // --- 12. albo dei record ---------------------------------------------------------------------------------------
  // Il luogo della cui zona si e' dentro, con la regola di zona() del cronista: le citta' hanno una zona di 80 caselle,
  // gli altri luoghi di 20, e fra piu' zone vince quella di cui si e' piu' vicini al centro in proporzione all'ampiezza
  function zona(luoghi, x, y, z) {
    var meglio = null, dist = Infinity;
    (luoghi || []).forEach(function (p) {
      if (p.z !== z) return;
      var d = Math.sqrt((p.x - x) * (p.x - x) + (p.y - y) * (p.y - y)) / (CITTA.indexOf(p.en) >= 0 ? 80 : 20);
      if (d <= 1 && d < dist) { dist = d; meglio = p; }
    });
    return meglio;
  }
  var PREPOSIZIONE = /^(a|ad|al|allo|alla|alle|agli|ai|all'|in|nel|nella|nei|negli|nelle|sul|sulla|presso|vicino|fra|tra|da)\b/i;
  function luogoDelRecord(x, luoghi) {
    var d = x.dettaglio || {}, l = null;
    if (typeof d.luogo === 'string' && d.luogo) {
      l = (luoghi || []).filter(function (p) { return p.en === d.luogo || p.nome === d.luogo; })[0];
      if (!l) return PREPOSIZIONE.test(d.luogo) ? d.luogo : 'presso ' + d.luogo;
    } else if (typeof x.x === 'number' && typeof x.y === 'number' && typeof x.z === 'number') {
      l = zona(luoghi, x.x, x.y, x.z);
    }
    return l ? l.arrivo || 'presso ' + l.nome : '';
  }
  function disegnaRecord(corpo) {
    return Promise.all([chiedi('record', { sessione: periodo }), dato('luoghi'), nomi()]).then(function (r) {
      var d = r[0], luoghi = r[1] || [];
      var schede = carriera() ? [['sempre', 'Di sempre'], ['sessione', 'Dell\'ultima sessione']] :
        [['sempre', 'Di sempre'], ['partita', 'Di questa partita'], ['sessione', periodo ? 'Della sessione scelta' : 'Dell\'ultima sessione']];
      if (!schede.some(function (s) { return s[0] === schedaRecord; })) schedaRecord = schede[0][0];
      var lista = d[schedaRecord] || [], perNome = {};
      lista.forEach(function (x) { perNome[x.record] = x; });
      var righe = RECORD.map(function (def) {
        var x = perNome[def.k];
        var testo = '<div class="record-testo"><h4>' + esc(def.titolo) + '</h4><p class="nota-grigia">' + esc(U6.maiuscola(def.misura)) + '</p></div>';
        if (!x) return '<li class="voce-record vuota">' + U6.tesseraHtml(def.tessera) + testo + '<p class="record-valore spento">ancora nessuno</p></li>';
        var det = x.dettaglio || {};
        var chiR = schedaRecord === 'sempre' ? avatarDi(det.partita || x.partita) : null;
        var luogo = daA(det, luoghi) || luogoDelRecord(x, luoghi), dove = luogo ? esc(luogo) : '';
        if (typeof x.x === 'number' && typeof x.y === 'number' && typeof x.z === 'number') {
          dove = '<a href="index.php#' + x.z + '/5/' + x.x + '/' + x.y + '">' + esc(luogo || LIVELLI[x.z] || 'sulla mappa') + '</a>';
        }
        var quando = esc(U6.dataReale(x.reale).split(',')[0]) + (x.gioco ? ' · ' + esc(giocoEsteso(x.gioco)) : '');
        var piu = def.dettagli ? def.dettagli(det).filter(Boolean).map(esc).join(' · ') : '';
        return '<li class="voce-record">' + U6.tesseraHtml(def.tessera) + testo +
          '<p class="record-valore"><span class="numero">' + esc(def.valore(x.valore)) + '</span>' + (piu ? ' <span class="record-chi">' + piu + '</span>' : '') + '</p>' +
          '<p class="record-dettagli nota-grigia">' + [chiR ? esc(chiR) : '', dove, quando].filter(Boolean).join(' · ') + '</p></li>';
      }).join('');
      var aiuti = !carriera() && riassunto.aiuti && riassunto.aiuti.si;
      corpo.innerHTML = '<div class="schede scelta-record" role="tablist" aria-label="Quali record">' + schede.map(function (s) {
        var si = s[0] === schedaRecord;
        return '<button type="button" role="tab" data-scheda-record="' + s[0] + '" aria-selected="' + si + '"' + (si ? '' : ' tabindex="-1"') + '>' + esc(s[1]) + '</button>';
      }).join('') + '</div>' +
        '<ol class="albo cartiglio" role="tabpanel" aria-label="' + esc(schede.filter(function (s) { return s[0] === schedaRecord; })[0][1]) + '">' + righe + '</ol>' +
        (schedaRecord === 'sessione' && d.ultima_sessione ? '<p class="nota-grigia">' + (periodo ? esc(U6.maiuscola(nomePeriodo())) : 'La sessione n. ' + d.ultima_sessione) + '.</p>' : '') +
        (aiuti ? '<p class="nota-grigia">' + bollo('con aiuti', '', 'aiuti') + ' Questa partita ha avuto aiuti: i suoi record non entrano fra quelli di sempre.</p>' : '') +
        '<p class="nota-grigia">Un record di sempre battuto si scrive anche nel Diario («Nuovo record»). Come i traguardi, i record contano tutto il vissuto: uno preso in un tratto poi annullato resta.' +
        (registroScelto() ? '' : cronacaConCubo() ? ' I record del registro (il colpo più forte, la battaglia più lunga, il nemico più temibile…) si contano dalla prossima sessione: ' +
          (carriera() ? 'le partite della carriera sono state giocate' : 'questa partita è stata giocata') + ' prima del registro.' :
          ' I record del registro (il colpo più forte, la battaglia più lunga, il nemico più temibile…) arrivano con un cronista più recente.') + '</p>';
    });
  }

  // --- 13. codex del completista ---------------------------------------------------------------------------------
  function disegnaCodex(corpo) {
    var carichi = [dato('catalogo'), dato('traguardi_generali'), dato('traguardi_nuovi'), nomi(), dato('luoghi'),
      dato('incantesimi'), registroScelto() ? cubo(['letture', 'comparse', 'uccisioni'], { tutto: true }) : null,
      carriera() || !riassunto.partita ? null : chiedi('spunte', { partita: riassunto.partita }).catch(function () { return null; }),
      registroScelto() ? chiedi('bestiario', { lettura: letturaDi('uccisioni') }).catch(function () { return null; }) : null];
    return Promise.all(carichi).then(function (r) {
      var catalogo = r[0] || { quest: [], traguardi: [] }, generali = r[1] || [], nuovi = r[2], luoghi = r[4] || [];
      var incantesimi = r[5] || { incantesimi: [], creature: [] }, c = r[6], spunte = r[7] && r[7].spunte || [], bs = r[8] && r[8].specie || {};
      var tutto = U6.spoiler() >= 2;
      var voci = [];
      // abitanti con un nome
      var noti = {};
      (riassunto.conosciuti || []).forEach(function (n) { noti[n] = true; });
      var abitanti = Object.keys(N.png).filter(function (id) { return N.png[id] && +id !== 1; });
      voci.push({ nome: 'Abitanti con un nome', tessera: 402, tot: abitanti.length,
        trovati: abitanti.filter(function (id) { return noti[id]; }).map(function (id) { return N.png[id]; }),
        mancanti: abitanti.filter(function (id) { return !noti[id]; }).map(function (id) { return N.png[id]; }) });
      // luoghi, citta', sotterranei
      var visti = {};
      (riassunto.luoghi || []).forEach(function (n) { visti[n] = true; });
      var nomeL = {};
      luoghi.forEach(function (p) { nomeL[p.en] = p.nome; });
      var gruppoLuoghi = function (nome, tessera, elenco) {
        voci.push({ nome: nome, tessera: tessera, tot: elenco.length,
          trovati: elenco.filter(function (n) { return visti[n]; }).map(function (n) { return nomeL[n] || n; }),
          mancanti: elenco.filter(function (n) { return !visti[n]; }).map(function (n) { return nomeL[n] || n; }) });
      };
      gruppoLuoghi('Luoghi', 614, luoghi.map(function (p) { return p.en; }));
      gruppoLuoghi('Città', 678, CITTA);
      gruppoLuoghi('Sotterranei', 630, SOTTERRANEI);
      // i testi letti (registro del motore)
      var libri = N.libri || {}, chiaviLibri = Object.keys(libri);
      if (c) {
        var letti = perChiave(c.letture, 'k2');
        voci.push({ nome: 'Testi leggibili', tessera: 690, tot: chiaviLibri.length || 128,
          trovati: chiaviLibri.filter(function (k) { return letti[k]; }).map(function (k) { return titoloTesto(libri[k]); }),
          mancanti: chiaviLibri.filter(function (k) { return !letti[k]; }).map(function (k) { return titoloTesto(libri[k]); }) });
      } else voci.push({ nome: 'Testi leggibili', tessera: 690, tot: chiaviLibri.length || 128, futuro: 'motore' });
      // incantesimi
      var posseduti = {};
      (riassunto.incantesimi || []).forEach(function (q) { posseduti[q] = true; });
      var inc = [];
      Object.keys(ORDINE_LIBRO).forEach(function (cc) {
        ORDINE_LIBRO[cc].forEach(function (n, i) { inc.push({ nome: N.inc[(cc - 1) * 16 + i].nome, si: !!posseduti[(cc - 1) * 16 + i] }); });
      });
      voci.push({ nome: 'Incantesimi', tessera: 568, tot: inc.length, trovati: inc.filter(function (x) { return x.si; }).map(function (x) { return x.nome; }),
        mancanti: inc.filter(function (x) { return !x.si; }).map(function (x) { return x.nome; }) });
      // le creature del Compendio: incontrate (comparse, uccise o viste dal registro)
      var creature = incantesimi.creature || [];
      if (c && (N.bestiario || []).length) {
        var uc = perChiave(c.uccisioni, 'k1'), cp = perChiave(c.comparse, 'k1');
        var perIndice = {};
        N.bestiario.forEach(function (b) {
          var i = typeof b.compendio === 'number' ? b.compendio : null;
          if (i === null) return;
          if (uc[b.obj] || cp[b.obj] || bs[b.obj]) perIndice[i] = true;
        });
        voci.push({ nome: 'Creature del Compendio', tessera: 694, tot: creature.length || 42,
          trovati: creature.map(function (x, i) { return perIndice[i] ? U6.maiuscola(x.nome) : null; }).filter(Boolean),
          mancanti: creature.map(function (x, i) { return perIndice[i] ? null : U6.maiuscola(x.nome); }).filter(Boolean) });
      } else voci.push({ nome: 'Creature del Compendio', tessera: 694, tot: creature.length || 42, futuro: 'motore' });
      // missioni e passi (dalla cronaca e dalle spunte a mano della partita)
      var fatti = {};
      (riassunto.passi || []).forEach(function (k) { fatti[k] = true; });
      spunte.forEach(function (s) { if (s.tipo === 'passo') fatti[s.chiave] = true; });
      var quest = catalogo.quest || [], passiTot = 0, passiFatti = 0, complete = [], incomplete = [], conPassi = [];
      quest.forEach(function (q) {
        var n = q.passi.filter(function (p) { return fatti[q.id + '/' + p.id]; }).length;
        passiTot += q.passi.length;
        passiFatti += n;
        if (n && n === q.passi.length) complete.push(q.titolo); else incomplete.push(q.titolo);
        if (n) conPassi.push(q.titolo + ' ' + n + '/' + q.passi.length);
      });
      voci.push({ nome: 'Missioni compiute', tessera: 571, tot: quest.length, trovati: complete, mancanti: incomplete });
      voci.push({ nome: 'Passi delle missioni', tessera: 691, tot: passiTot, n: passiFatti, trovati: conPassi, mancanti: null });
      // traguardi: il catalogo, i generali e i nuovi che la pagina mostra (tutti e cinque i gruppi, senza i sospesi)
      var presi = {};
      (riassunto.traguardi || []).forEach(function (k) { presi[k] = true; });
      (riassunto.traguardi_carriera || []).forEach(function (k) { presi[k] = true; });
      spunte.forEach(function (s) { if (s.tipo === 'traguardo') presi[s.chiave] = true; });
      var elencoNuovi = (Array.isArray(nuovi) ? nuovi : (nuovi && nuovi.traguardi) || []).filter(function (t) { return t && t.id && !t.sospeso; });
      var tuttiT = (catalogo.traguardi || []).concat(generali, elencoNuovi), vistiT = {};
      tuttiT = tuttiT.filter(function (t) { if (vistiT[t.id]) return false; vistiT[t.id] = true; return true; });
      voci.push({ nome: 'Traguardi', tessera: 592, tot: tuttiT.length,
        trovati: tuttiT.filter(function (t) { return presi[t.id]; }).map(function (t) { return t.titolo; }),
        mancanti: tuttiT.filter(function (t) { return !presi[t.id]; }).map(function (t) { return t.segreto && !tutto ? null : t.titolo; }) });
      // rune e pietre lunari
      var oggetti = {};
      (riassunto.oggetti || []).forEach(function (o) { oggetti[o] = true; });
      var nomiRune = ['Onestà', 'Compassione', 'Valore', 'Giustizia', 'Sacrificio', 'Onore', 'Spiritualità', 'Umiltà'];
      voci.push({ nome: 'Rune delle virtù', tessera: 872, tot: 8, trovati: RUNE.filter(function (o) { return oggetti[o]; }).map(function (o) { return nomiRune[o - 242]; }),
        mancanti: RUNE.filter(function (o) { return !oggetti[o]; }).map(function (o) { return nomiRune[o - 242]; }) });
      var pietre = (quest.filter(function (q) { return q.id === 'pietre_lunari'; })[0] || { passi: [] }).passi;
      voci.push({ nome: 'Pietre lunari raccolte', tessera: 605, tot: pietre.length || 8, n: pietre.filter(function (p) { return fatti['pietre_lunari/' + p.id]; }).length,
        trovati: null, mancanti: null });

      var righe = voci.map(function (v) {
        var testa = U6.tesseraHtml(v.tessera) + '<span class="codex-nome">' + esc(v.nome) + '</span>';
        if (v.futuro) {
          return '<li class="voce-codex futura"><div class="codex-riga">' + testa + '<span class="codex-conto numero">?/' + v.tot + '</span></div>' +
            '<p class="nota-grigia">' + (!cronacaConCubo() ? U6.maiuscola(MOTORE) + '.' :
              'Col registro degli eventi: ' + (carriera() ? 'le partite della carriera sono state giocate' : 'questa partita è stata giocata') + ' prima del registro.') + '</p></li>';
        }
        var n = v.n !== undefined ? v.n : v.trovati.length, p = v.tot ? Math.round(n / v.tot * 100) : 0;
        var dentro = '';
        if (v.trovati) dentro += '<p><span class="codex-etichetta">Trovati:</span> ' + (v.trovati.length ? esc(v.trovati.join(', ')) : '<span class="vuoto">nessuno</span>') + '.</p>';
        if (v.mancanti) {
          var nominabili = v.mancanti.filter(Boolean), segreti = v.mancanti.length - nominabili.length;
          if (!v.mancanti.length) dentro += '<p><span class="codex-etichetta">Mancano:</span> nessuno. Completo!</p>';
          else if (tutto) {
            dentro += '<p><span class="codex-etichetta">Mancano:</span> ' + esc(nominabili.join(', ')) + (segreti ? (nominabili.length ? '; e ' : '') + conta(segreti, 'segreto', 'segreti') : '') + '.</p>';
          } else {
            dentro += '<p><span class="codex-etichetta">Mancano:</span> ' + v.mancanti.length + '. Si nominano con lo spoiler «Tutto» ' +
              '<button type="button" class="come-link" data-apri-preferenze aria-haspopup="dialog">(Preferenze)</button>.</p>';
          }
        }
        return '<li class="voce-codex"><details><summary class="codex-riga">' + testa +
          '<span class="barra-fiamma piccola" role="progressbar" aria-valuenow="' + n + '" aria-valuemin="0" aria-valuemax="' + v.tot + '" aria-label="' + esc(v.nome) + '"><span style="width:' + p + '%"></span></span>' +
          '<span class="codex-conto numero">' + n + '/' + v.tot + '</span></summary>' +
          (dentro ? '<div class="codex-dentro">' + dentro + '</div>' : '') + '</details></li>';
      }).join('');
      corpo.innerHTML = '<p class="nota-grigia">Quanto avete visto di Britannia, voce per voce: un clic apre i trovati e i mancanti. ' +
        (tutto ? 'Con lo spoiler «Tutto» si nomina anche ciò che manca, segreti compresi.' : 'Ciò che manca si conta ma non si nomina (lo spoiler si sceglie nelle Preferenze).') +
        (carriera() ? ' Nella carriera vale l\'unione di tutte le partite.' : '') + '</p><ol class="codex">' + righe + '</ol>';
    });
  }

  // --- 14. confronto fra partite e carriera (3.6) ----------------------------------------------------------------
  // le misure di sintesi, nell'ordine della tabella: chiave, nome, come si scrive, se vince il piu' basso, e come la
  // carriera le mette insieme (carriera): 'somma' quelle che si sommano (ogni partita conta le sue: anche i giorni,
  // che l'API da' vissuti, giorni_vissuti()), 'unione' quelle che fra partite si ripetono (un luogo, un abitante, un
  // traguardo, un passo visti in due partite valgono una volta: il valore della carriera e' quello del riassunto),
  // 'massimo' i valori raggiunti, null quelle che non si mettono insieme (il karma di adesso). solo: la misura viene
  // dal registro degli eventi (null per le partite giocate prima: «—»)
  var MISURE = [
    { k: 'secondi', nome: 'Ore di gioco', f: durata, carriera: 'somma' },
    { k: 'sessioni', nome: 'Sessioni', f: numero, carriera: 'somma' },
    { k: 'giorni', nome: 'Giorni vissuti in Britannia', f: numero, carriera: 'somma' },
    { k: 'livello', nome: 'Livello dell\'Avatar', f: numero, carriera: 'massimo' },
    { k: 'esperienza', nome: 'Esperienza dell\'Avatar', f: numero, carriera: 'massimo' },
    { k: 'karma', nome: 'Karma', f: numero, carriera: null },
    { k: 'karma_max', nome: 'Karma più alto', f: numero, carriera: 'massimo' },
    { k: 'uccisioni', nome: 'Nemici abbattuti', f: numero, carriera: 'somma' },
    { k: 'incantesimi', nome: 'Incantesimi lanciati', f: numero, carriera: 'somma', solo: true },
    { k: 'oro_max', nome: 'L\'oro più alto', f: numero, carriera: 'massimo' },
    { k: 'oro_speso', nome: 'Oro speso', f: numero, carriera: 'somma', solo: true },
    { k: 'dialoghi', nome: 'Conversazioni', f: numero, carriera: 'somma', solo: true },
    { k: 'letture', nome: 'Letture', f: numero, carriera: 'somma', solo: true },
    { k: 'luoghi', nome: 'Luoghi visitati', f: numero, carriera: 'unione', unione: function () { return stat('luoghi_visitati'); } },
    { k: 'png', nome: 'Abitanti conosciuti', f: numero, carriera: 'unione', unione: function () { return stat('png_conosciuti'); } },
    { k: 'passi', nome: 'Passi a piedi', f: numero, carriera: 'somma' },
    { k: 'morti', nome: 'Cadute dell\'Avatar', f: numero, meno: true, carriera: 'somma' },
    { k: 'compagni_caduti', nome: 'Compagni caduti', f: numero, meno: true, carriera: 'somma' },
    { k: 'traguardi', nome: 'Traguardi', f: numero, carriera: 'unione', unione: function () {
      var u = {};
      (riassunto.traguardi || []).concat(riassunto.traguardi_carriera || []).forEach(function (t) { u[t] = true; });
      return Object.keys(u).length;
    } },
    { k: 'passi_missioni', nome: 'Passi delle missioni', f: numero, carriera: 'unione', unione: function () { return (riassunto.passi || []).length; } },
    { k: 'finale', nome: 'Finale', f: function (v) { return v ? 'sì' : 'no'; }, carriera: 'massimo' }
  ];
  var MISURE_GRAFICO = [['karma', 'Karma'], ['esperienza', 'Esperienza dell\'Avatar'], ['uccisioni', 'Nemici abbattuti'], ['oro', 'Oro']];
  // i secondi di gioco attivo dalle sessioni [[inizio, fine, secondi]] fino all'istante t (come secondi_fino() dell'API)
  function secondiFino(sessioni, t) {
    var fine = ms(t);
    if (fine === null) return null;
    var s = 0;
    (sessioni || []).forEach(function (x) {
      var a = ms(x[0]);
      if (a === null || a > fine) return;
      var b = ms(x[1]);
      if (b === null || b <= a) b = a + Math.max(1, +x[2] || 0) * 1000;
      s += b <= fine ? +x[2] || 0 : (+x[2] || 0) * (fine - a) / (b - a);
    });
    return s;
  }
  function nomeCorto(p) { return String(p.avatar).slice(0, 7) + ' ' + p.id; }

  function disegnaConfronto(corpo, l) {
    if (carriera()) return disegnaCarriera(corpo, l);
    var partite = (riassunto.partite || []).filter(function (p) { return +p.id !== +riassunto.partita; });
    confronto.altre = (confronto.altre || []).filter(function (id) { return partite.some(function (p) { return +p.id === +id; }); }).slice(0, 3);
    var scelte = '<fieldset class="scelta-confronto"><legend>Mettete accanto (fino a tre)</legend>' + (partite.length ? partite.map(function (p) {
      var si = confronto.altre.indexOf(+p.id) >= 0;
      return '<label class="interruttore"><input type="checkbox" data-confronta="' + p.id + '"' + (si ? ' checked' : '') +
        (!si && confronto.altre.length >= 3 ? ' disabled' : '') + '> ' + esc(nomePartita(p)) + '</label>';
    }).join('') : '<p class="nota-grigia">Non ci sono altre partite nella cronaca.</p>') + '</fieldset>';
    var ids = [+riassunto.partita].concat(confronto.altre);
    return Promise.all([chiedi('confronto', { partite: ids.join(','), lettura: letturaDi('uccisioni') }), dato('catalogo'), dato('traguardi_generali'), dato('traguardi_nuovi')]).then(function (r) {
      var lista = r[0].partite || [];
      var html = scelte;
      // il grafico: la stessa misura per ogni partita, sui giorni di gioco o sulle ore di gioco attivo
      var misura = MISURE_GRAFICO.some(function (m) { return m[0] === confronto.misura; }) ? confronto.misura : 'karma';
      var asseC = confronto.asse === 'reale' ? 'reale' : 'gioco';
      var serie = lista.map(function (p) {
        var righe = (p.serie || {})[misura] || [];
        var pts = [], ultimoX = -Infinity;
        righe.forEach(function (x) {
          var vx = asseC === 'gioco' ? (minutiGioco(x[1]) === null ? null : (minutiGioco(x[1]) - AVVIO) / 1440) : (secondiFino(p.sessioni, x[0]) === null ? null : secondiFino(p.sessioni, x[0]) / 3600);
          if (vx === null) return;
          vx = Math.max(vx, ultimoX);
          ultimoX = vx;
          pts.push({ x: vx, y: x[2] });
        });
        return { nome: nomePartita(p), etichetta: nomeCorto(p), punti: pts };
      }).filter(function (s) { return s.punti.length; });
      html += '<div class="comandi-confronto"><label class="campo-calore">Che cosa <select data-confronto-misura>' + MISURE_GRAFICO.map(function (m) {
        return '<option value="' + m[0] + '"' + (m[0] === misura ? ' selected' : '') + '>' + esc(m[1]) + '</option>';
      }).join('') + '</select></label><div class="scelte" role="group" aria-label="Asse del confronto">' +
        '<button type="button" data-confronto-asse="gioco" aria-pressed="' + (asseC === 'gioco') + '"' + (asseC === 'gioco' ? ' class="attivo"' : '') + '>Giorni di gioco</button>' +
        '<button type="button" data-confronto-asse="reale" aria-pressed="' + (asseC === 'reale') + '"' + (asseC === 'reale' ? ' class="attivo"' : '') + '>Ore di gioco</button></div></div>';
      var nomeMisura = MISURE_GRAFICO.filter(function (m) { return m[0] === misura; })[0][1];
      if (serie.length) {
        var ys = [];
        serie.forEach(function (s) { s.punti.forEach(function (q) { ys.push(q.y); }); });
        var maxY = misura === 'karma' ? 99 : Math.max(1, Math.max.apply(null, ys));
        var xs = [];
        serie.forEach(function (s) { s.punti.forEach(function (q) { xs.push(q.x); }); });
        var x0 = Math.min.apply(null, xs), x1 = Math.max.apply(null, xs);
        var tx = function (x) { return asseC === 'gioco' ? 'giorno ' + numero(Math.floor(x)) : durata(x * 3600); };
        html += G.linee(serie, {
          titolo: nomeMisura + ': il confronto', descrizione: 'La stessa misura per ogni partita, ' + (asseC === 'gioco' ? 'sui giorni di gioco dall\'inizio (4 luglio 161)' :
            'sulle ore di gioco attivo dall\'inizio della partita') + ': ogni linea ha il suo tratto, e in fondo il nome della partita.',
          larghezza: l, altezza: 72, minY: 0, maxY: maxY, segniY: [0, Math.round(maxY / 2), maxY],
          segniX: x1 > x0 ? [{ x: x0, testo: tx(x0) }, { x: x1, testo: tx(x1) }] : [{ x: x0, testo: tx(x0) }],
          tabella: { intestazioni: ['Partita', 'Primo valore', 'Ultimo valore', 'Punti'], numeriche: [false, true, true, true],
            righe: serie.map(function (s) { return [s.nome, numero(s.punti[0].y), numero(s.punti[s.punti.length - 1].y), numero(s.punti.length)]; }) }
        });
      } else html += vuoto('Nessuna serie da confrontare per ' + nomeMisura.toLowerCase() + '.');
      html += tabellaMisure(lista, false);
      html += tempiAiTraguardi(lista, r[1], r[2], r[3]);
      corpo.innerHTML = html;
    });
  }
  // da quando la partita ha il registro degli eventi (riga in cima alla tabella delle misure)
  function registroDi(p) {
    var r = p.registro || {};
    if (r.stato === 'completo') return 'tutta la partita';
    if (r.stato === 'parziale') return r.dal ? 'dal ' + dataBreve(ms(r.dal), true) : 'in parte';
    return 'no: contatori e stime';
  }
  // La tabella delle misure, una colonna per partita; il migliore in evidenza. conCarriera: con la carriera (la somma,
  // l'unione o il massimo, secondo la misura: MISURE.carriera), la media per partita, la migliore e la peggiore
  function tabellaMisure(lista, conCarriera) {
    if (!lista.length) return '';
    var conCubo2 = cronacaConCubo();
    var testa = '<tr><th scope="col">Misura</th>' + lista.map(function (p) { return '<th scope="col" class="numero">' + esc(nomeCorto(p)) + '</th>'; }).join('') +
      (conCarriera ? '<th scope="col" class="numero">Carriera</th><th scope="col" class="numero">Media</th><th scope="col">Migliore</th><th scope="col">Peggiore</th>' : '') + '</tr>';
    var mancanti = false;
    var righe = (conCubo2 ? '<tr><th scope="row">Registro degli eventi</th>' + lista.map(function (p) {
      return '<td class="numero">' + esc(registroDi(p)) + '</td>';
    }).join('') + (conCarriera ? '<td class="numero">—</td><td class="numero">—</td><td>—</td><td>—</td>' : '') + '</tr>' : '') + MISURE.map(function (m) {
      var valori = lista.map(function (p) { var v = p.misure ? p.misure[m.k] : null; return typeof v === 'number' ? v : null; });
      var noti = valori.filter(function (v) { return v !== null; });
      if (!noti.length) return '';
      var best = m.meno ? Math.min.apply(null, noti) : Math.max.apply(null, noti), peggio = m.meno ? Math.max.apply(null, noti) : Math.min.apply(null, noti);
      var stime = false;
      var celle = valori.map(function (v, i) {
        var si = v !== null && v === best && noti.length > 1;
        var p = lista[i], segno = m.k === 'uccisioni' && p.misure.uccisioni_stima ? ' ' + stima() : '';
        if (segno) stime = true;
        var vuota = '—';
        if (v === null && m.solo && conCubo2 && (p.registro || {}).stato === 'assente') {
          vuota = '<span class="nd" title="non misurato: la partita è stata giocata prima del registro degli eventi">—</span>';
          mancanti = true;
        }
        return '<td class="numero' + (si ? ' migliore' : '') + '">' + (v === null ? vuota : esc(m.f(v))) + segno + (si ? '<span class="nascosto"> (il migliore)</span>' : '') + '</td>';
      }).join('');
      if (conCarriera) {
        var tot = noti.reduce(function (a, b) { return a + b; }, 0), car = '—';
        if (m.carriera === 'somma') car = esc(m.f(tot)) + (stime ? ' ' + stima() : '');
        else if (m.carriera === 'massimo') car = esc(m.f(Math.max.apply(null, noti)));
        else if (m.carriera === 'unione') { var u = m.unione(); car = typeof u === 'number' ? esc(m.f(u)) : '—'; }
        // il peggiore c'e' solo se e' diverso dal migliore: con un valore noto solo, o tutti pari (il Finale, dove le
        // partite senza finale non hanno un valore e restano fuori), la colonna resta «—»
        var iBest = valori.indexOf(best), iPeggio = valori.indexOf(peggio);
        celle += '<td class="numero">' + car + '</td><td class="numero">' + (m.k === 'finale' ? '—' : esc(m.f(tot / noti.length))) + '</td>' +
          '<td>' + esc(nomeCorto(lista[iBest])) + '</td><td>' + (noti.length > 1 && peggio !== best ? esc(nomeCorto(lista[iPeggio])) : '—') + '</td>';
      }
      return '<tr><th scope="row">' + esc(m.nome) + '</th>' + celle + '</tr>';
    }).join('');
    return h3(conCarriera ? 'La carriera, partita per partita' : 'Le misure a confronto') + '<div class="scorre"><table class="tabella-scheda tabella-confronto"><thead>' + testa +
      '</thead><tbody>' + righe + '</tbody></table></div><p class="nota-grigia">In evidenza il migliore di ogni misura (per le cadute, il meno).' +
      ' I giorni sono quelli vissuti: una partita nata da un\'altra («da adesso è una partita nuova», «dividi da qui») conta solo quelli dopo la nascita.' +
      (conCubo2 ? ' Uccisioni, incantesimi e cadute vengono dal registro degli eventi per le partite che l\'hanno, dai contatori del cronista e dalle stime per quelle giocate prima' +
        (mancanti ? ': le misure che solo il registro conta, per loro, restano «—»' : '') + '.' : '') +
      (conCarriera ? ' Nella colonna della carriera si sommano le misure che si sommano; luoghi, abitanti, traguardi (con quelli di carriera) e passi delle missioni sono contati ' +
        'una volta sola anche se le partite li hanno in comune, come nel Codex; per livello, esperienza, karma più alto e oro vale il più alto. La media è per partita.' : '') +
      (lista.some(function (p) { return p.aiuti; }) ? ' Le partite «con aiuti» sono nella tabella, ma i loro record non valgono per quelli di sempre.' : '') + '</p>';
  }
  // i tempi ai traguardi e ai passi delle missioni: una riga per traguardo o passo, una colonna per partita, il piu'
  // veloce (in ore di gioco attivo) in evidenza
  function tempiAiTraguardi(lista, catalogo, generali, nuovi) {
    if (lista.length < 2) return '<p class="nota-grigia">Scegliete almeno un\'altra partita per vedere i tempi ai traguardi e ai passi delle missioni.</p>';
    var titoli = {};
    ((catalogo || {}).traguardi || []).concat(generali || [], Array.isArray(nuovi) ? nuovi : (nuovi && nuovi.traguardi) || []).forEach(function (t) { if (t && t.id) titoli['t:' + t.id] = t.titolo; });
    ((catalogo || {}).quest || []).forEach(function (q) { (q.passi || []).forEach(function (p) { titoli['p:' + q.id + '/' + p.id] = q.titolo + ': ' + (p.testo || p.id); }); });
    var voci = {};
    lista.forEach(function (p, i) {
      [['t:', p.traguardi], ['p:', p.passi]].forEach(function (g) {
        Object.keys(g[1] || {}).forEach(function (k) { (voci[g[0] + k] = voci[g[0] + k] || [])[i] = g[1][k]; });
      });
    });
    // solo cio' che almeno due partite hanno raggiunto (il confronto), dal primo raggiunto. Un traguardo o un passo
    // «già compiuto prima del diario» (v[3], ereditato: era gia' vero al primo stato di una partita presa a meta') non ha
    // un tempo: si scrive cosi' e non concorre al piu' veloce
    var aTempo = function (v) { return v && !v[3] && v[2] !== null && v[2] !== undefined; };
    var chiavi = Object.keys(voci).filter(function (k) { return voci[k].filter(Boolean).length >= 2; });
    if (!chiavi.length) return h3('Tempi ai traguardi e ai passi') + vuoto('Nessun traguardo e nessun passo raggiunto da almeno due delle partite scelte.');
    var primo = function (k) {
      var t = voci[k].filter(aTempo).map(function (x) { return x[2]; });
      return t.length ? Math.min.apply(null, t) : Infinity;
    };
    chiavi.sort(function (a, b) { return primo(a) - primo(b) || (a < b ? -1 : 1); });
    var ereditati = false;
    var righe = chiavi.slice(0, 80).map(function (k) {
      var tempi = lista.map(function (p, i) { return aTempo(voci[k][i]) ? voci[k][i][2] : null; });
      var noti = tempi.filter(function (v) { return v !== null; }), best = noti.length > 1 ? Math.min.apply(null, noti) : null;
      return '<tr><th scope="row">' + esc(titoli[k] || k.slice(2)) + '</th>' + lista.map(function (p, i) {
        var v = voci[k][i];
        if (!v) return '<td class="numero spento">—</td>';
        if (v[3]) {
          ereditati = true;
          return '<td class="numero spento">prima del diario<span class="nascosto"> (già compiuto quando il cronista ha visto la partita la prima volta)</span></td>';
        }
        var giorni = minutiGioco(v[1]) !== null ? Math.floor((minutiGioco(v[1]) - AVVIO) / 1440) : null;
        var si = best !== null && tempi[i] === best;
        return '<td class="numero' + (si ? ' migliore' : '') + '">' + (v[2] !== null ? esc(durata(v[2])) : '—') + (giorni !== null ? '<br><span class="spento">giorno ' + numero(giorni) + '</span>' : '') +
          (si ? '<span class="nascosto"> (il più veloce)</span>' : '') + '</td>';
      }).join('') + '</tr>';
    }).join('');
    return h3('Tempi ai traguardi e ai passi') + '<p class="nota-grigia">Il tempo di gioco attivo dall\'inizio della partita e il giorno di gioco in cui ognuna l\'ha raggiunto; in evidenza la più veloce.' +
      (ereditati ? ' «Prima del diario»: già compiuto quando il cronista ha visto la partita la prima volta (un salvataggio avanzato): non ha un tempo, e non concorre.' : '') + '</p>' +
      '<div class="scorre"><table class="tabella-scheda tabella-confronto"><thead><tr><th scope="col">Traguardo o passo</th>' +
      lista.map(function (p) { return '<th scope="col" class="numero">' + esc(nomeCorto(p)) + '</th>'; }).join('') + '</tr></thead><tbody>' + righe + '</tbody></table></div>' +
      (chiavi.length > 80 ? '<p class="nota-grigia">I primi 80 di ' + numero(chiavi.length) + '.</p>' : '');
  }
  function disegnaCarriera(corpo, l) {
    return chiedi('confronto', { partite: 'tutte', lettura: letturaDi('uccisioni') }).then(function (r) {
      var lista = r.partite || [];
      if (!lista.length) { corpo.innerHTML = vuoto('Nessuna partita, per ora.'); return; }
      corpo.innerHTML = '<p class="nota-grigia">Tutte le partite vive, ognuna con le sue misure: la carriera, la media per partita, la migliore e la peggiore. Per mettere due partite accanto, sceglietene una in cima alla pagina.</p>' +
        tabellaMisure(lista, true);
    });
  }

  // --- i riquadri: quando disegnarli -----------------------------------------------------------------------------
  var DISEGNA = { occhio: disegnaOcchio, compagnia: disegnaCompagnia, tempo: disegnaTempo, viaggi: disegnaViaggi, battaglie: disegnaBattaglie,
    magia: disegnaMagia, economia: disegnaEconomia, sapere: disegnaSapere, vita: disegnaVita, karma: disegnaKarma,
    bestiario: disegnaBestiario, record: disegnaRecord, codex: disegnaCodex, confronto: disegnaConfronto };
  // quelli che cambiano col livello di spoiler (l'economia dalla F6.8: i collegamenti del libro mastro al Manuale)
  var CON_SPOILER = ['sapere', 'codex', 'bestiario', 'economia'];

  function riquadri() { return Array.prototype.slice.call(document.querySelectorAll('details.riquadro')); }

  // disegna un riquadro aperto (se non e' gia' disegnato per questa partita, larghezza, spoiler, asse, lettura e periodo);
  // la promessa si compie a disegno finito
  function disegnaRiquadro(det, forza) {
    var k = det.getAttribute('data-riquadro'), corpo = det.querySelector('.riquadro-corpo');
    if (!riassunto || !det.open || !DISEGNA[k]) return Promise.resolve();
    var l = larghezzaDi(corpo), fatto = disegnati[k], mio = giro;
    var firma = { giro: giro, larghezza: l, spoiler: U6.spoiler(), asse: asse, lettura: lettura, periodo: periodo };
    if (!forza && fatto && JSON.stringify(fatto) === JSON.stringify(firma)) return Promise.resolve();
    disegnati[k] = firma;
    if (!(riassunto.partite || []).length) {
      corpo.innerHTML = vuoto('Niente da contare: la cronaca non ha ancora partite.');
      return Promise.resolve();
    }
    if (!corpo.innerHTML) corpo.innerHTML = '<p class="caricamento" role="status"><span class="ankh-gira" aria-hidden="true"></span> Un momento…</p>';
    det.setAttribute('aria-busy', 'true');
    var esito;
    try { esito = DISEGNA[k](corpo, l); } catch (e) { esito = Promise.reject(e); }
    return Promise.resolve(esito).then(function () {
      if (mio === giro) det.removeAttribute('aria-busy');
    }, function (e) {
      if (mio !== giro) return;
      det.removeAttribute('aria-busy');
      delete disegnati[k];
      if (window.console) console.info('riquadro ' + k + ':', e);
      var riprova = e && e.riprova;
      corpo.innerHTML = '<p class="errore-modulo" role="alert">' + (riprova ? 'La cronaca è momentaneamente illeggibile: riprovo fra poco.' :
        'Questo riquadro non si è potuto disegnare.') + '</p>';
      if (riprova) setTimeout(function () { if (mio === giro) disegnaRiquadro(det, true); }, 5000);
    });
  }

  function disegnaAperti(forza) {
    return Promise.all(riquadri().map(function (d) { return disegnaRiquadro(d, forza).catch(function () { return null; }); }));
  }

  // --- l'ancora #riquadro-<chiave> -------------------------------------------------------------------------------
  // Il Diario porta ai primati con statistiche.php#riquadro-record («nell'albo»): il riquadro dell'ancora si apre (senza
  // ricordarlo fra gli aperti) e, al primo caricamento, quando i riquadri sopra sono disegnati, torna in vista
  var apertoDaAncora = null, daPortareInVista = null;
  function apriAncora() {
    var m = /^#riquadro-([a-z]+)$/.exec(location.hash || ''), det = m && el('riquadro-' + m[1]);
    if (!det || !det.matches('details.riquadro')) return null;
    if (!det.open) {
      apertoDaAncora = det;
      det.open = true;
    }
    return det;
  }

  // --- il riassunto ----------------------------------------------------------------------------------------------
  function statoPagina(t) { el('stato-annali').textContent = t || ''; }
  // la regola del registro, detta in cima alla pagina: da quando i conteggi del registro valgono, e che cosa vale prima
  function notaRegistro() {
    if (!cronacaConCubo() || !(riassunto.partite || []).length) return '';   // senza partite, niente da dire (onda 1, D11)
    var r = riassunto.registro || {}, sr = riassunto.senza_registro || {};
    if (carriera()) {
      var senza = (sr.partite || []).slice().sort(function (a, b) { return a - b; });
      if (r.stato === 'assente') return 'Le partite della carriera sono state giocate tutte prima del registro degli eventi: valgono i contatori del cronista e le stime.';
      if (!senza.length) return '';
      return 'Registro degli eventi: i suoi conteggi vengono dalle partite che l\'hanno; ' + (senza.length === 1 ? 'la partita ' + elencoNumeri(senza) + ' è stata giocata' :
        'le partite ' + elencoNumeri(senza) + ' sono state giocate') + ' prima, e a nemici abbattuti (in stima), cadute, resurrezioni, riposi, portali, caricamenti e karma perso ' +
        'si aggiungono i loro contatori del cronista (e il loro calo del karma, se è il più forte), e alle bevute quelle della loro serie dell\'alcol.';
    }
    if (r.stato === 'assente') {
      return 'Partita giocata prima del registro degli eventi: valgono i contatori del cronista e le stime, come negli Annali di prima. I conteggi del registro (colpi, danni, ' +
        'incantesimi, dialoghi…) cominciano dalla prossima sessione.';
    }
    if (r.stato === 'parziale') {
      var n = (r.senza || []).length;
      return 'Il registro degli eventi segue questa partita ' + (r.dal ? 'dal ' + dataOra(r.dal) : 'solo in parte') + ': i suoi conteggi valgono da allora' +
        (n ? ' (' + (n === 1 ? 'una sessione di prima, nel Periodo «senza registro», non è misurata' : numero(n) + ' sessioni di prima, nel Periodo «senza registro», non sono misurate') + ')' : '') +
        '; i contatori del cronista (tempo, luoghi, karma adesso e più alto, e le cadute e il karma perso «in tutta la partita») valgono per la partita intera.';
    }
    return '';
  }

  function carica() {
    clearTimeout(attesaRiprova);
    var mio = ++giro;
    cache = {};
    disegnati = {};
    statoPagina('');
    chiedi('statistiche').then(function (d) {
      if (mio !== giro) return null;
      // la partita ricordata non c'e' piu' nella cronaca: si dimentica e si torna alla piu' recente, dicendolo
      if (scelta !== null && scelta !== 0 && d.partita !== 0 && !(d.partite || []).some(function (p) { return +p.id === +d.partita; })) {
        scelta = null;
        U6.scrivi('statistiche.partita', null);
        persa = true;
        carica();
        return null;
      }
      riassunto = d;
      // il periodo ricordato per questa partita, se la sessione c'e' ancora
      return (carriera() ? Promise.resolve({ sessioni: [] }) : chiedi('sessioni')).then(function (s) {
        if (mio !== giro) return;
        sessioniPartita = (s.sessioni || []).filter(function (x) { return x && x.id; });
        var ricordato = carriera() ? null : periodi[riassunto.partita];
        periodo = ricordato && sessioniPartita.some(function (x) { return +x.id === +ricordato; }) && registroScelto() ? +ricordato : null;
        disegnaScelta();
        disegnaPeriodo();
        disegnaLettura();
        aggiornaEsporta();
        disegnaViandante();
        var note = [];
        if (persa) note.push('La partita scelta l\'ultima volta non è più nella cronaca' + ((d.partite || []).length ? ': ecco la più recente.' : '.'));
        persa = false;
        if (!carriera() && riassunto.aiuti && riassunto.aiuti.si) note.push('Partita con aiuti: i suoi record non valgono per quelli di sempre.');
        note.push(notaRegistro());
        statoPagina(note.filter(Boolean).join(' '));
        riquadri().forEach(function (det) { det.querySelector('.riquadro-corpo').innerHTML = ''; });
        disegnaAperti(true).then(function () {
          var det = daPortareInVista;
          if (mio !== giro || !det) return;
          daPortareInVista = null;
          det.scrollIntoView({ block: 'start' });
        });
      });
    }).catch(function (e) {
      if (mio !== giro) return;
      var riprova = e && e.riprova;
      statoPagina(riprova ? 'La cronaca è momentaneamente illeggibile: riprovo fra poco.' : 'Gli annali non si sono potuti leggere: ' + (e && e.errore || 'errore') + '.');
      if (riprova) attesaRiprova = setTimeout(carica, 5000);
    });
  }

  // --- avvio -----------------------------------------------------------------------------------------------------
  el('partita').addEventListener('change', function () {
    var v = parseInt(this.value, 10);
    scelta = isNaN(v) ? null : v;
    U6.scrivi('statistiche.partita', scelta);
    riassunto = null;
    carica();
  });
  el('periodo').addEventListener('change', function () {
    var v = parseInt(this.value, 10);
    periodo = isNaN(v) ? null : v;
    if (riassunto && !carriera()) {
      if (periodo) periodi[riassunto.partita] = periodo; else delete periodi[riassunto.partita];
      U6.scrivi('statistiche.periodi', periodi);
    }
    datiBattaglie = null;
    tutteBattaglie = false;
    disegnaLettura();
    disegnaAperti(false);
  });
  el('lettura').addEventListener('click', function (e) {
    var b = e.target.closest('[data-lettura]');
    if (!b) return;
    lettura = b.getAttribute('data-lettura');
    U6.scrivi('statistiche.lettura', lettura);
    disegnaLettura();
    datiBattaglie = null;
    disegnaAperti(false);
  });

  riquadri().forEach(function (det) {
    var k = det.getAttribute('data-riquadro');
    if (typeof aperti[k] === 'boolean') det.open = aperti[k];
    det.addEventListener('toggle', function () {
      if (apertoDaAncora === det && det.open) apertoDaAncora = null;
      else {
        if (apertoDaAncora === det) apertoDaAncora = null;
        aperti[k] = det.open;
        U6.scrivi('statistiche.aperti', aperti);
      }
      if (det.open) disegnaRiquadro(det);
    });
  });
  daPortareInVista = apriAncora();
  window.addEventListener('hashchange', function () {
    var det = apriAncora();
    if (det) disegnaRiquadro(det);
  });

  // il fuoco torna sul controllo equivalente, ridisegnato
  function rimettiFuoco(det, selettore) {
    var n = det && det.querySelector(selettore);
    if (n) n.focus();
  }

  // i controlli dentro i riquadri: l'asse del tempo, le schede dei record, l'ordine delle battaglie, il confronto
  el('riquadri').addEventListener('click', function (e) {
    var b = e.target.closest('[data-asse]');
    if (b) {
      asse = b.getAttribute('data-asse') === 'reale' ? 'reale' : 'gioco';
      U6.scrivi('statistiche.asse', asse);
      var qui = b.closest('details.riquadro');
      ['karma', 'economia', 'vita'].forEach(function (k) {
        var d = el('riquadro-' + k);
        if (!d) return;
        disegnaRiquadro(d, true).then(function () { if (d === qui) rimettiFuoco(d, '[data-asse="' + asse + '"]'); });
      });
      return;
    }
    var s = e.target.closest('[data-scheda-record]');
    if (s) {
      schedaRecord = s.getAttribute('data-scheda-record');
      U6.scrivi('statistiche.record', schedaRecord);
      var aveva = !!(document.activeElement && document.activeElement.closest && document.activeElement.closest('[data-scheda-record]'));
      disegnaRiquadro(el('riquadro-record'), true).then(function () { if (aveva) rimettiFuoco(el('riquadro-record'), '[data-scheda-record="' + schedaRecord + '"]'); });
      return;
    }
    var o = e.target.closest('[data-ordina]');
    if (o) {
      var col = o.getAttribute('data-ordina');
      ordineBattaglie = { col: col, giu: ordineBattaglie.col === col ? !ordineBattaglie.giu : col !== 'dove' && col !== 'esito' };
      U6.scrivi('statistiche.ordine_battaglie', ordineBattaglie);
      disegnaTabellaBattaglie();
      rimettiFuoco(el('riquadro-battaglie'), '[data-ordina="' + col + '"]');
      return;
    }
    if (e.target.closest('[data-tutte-battaglie]')) {
      tutteBattaglie = true;
      disegnaTabellaBattaglie();
      return;
    }
    var ca = e.target.closest('[data-confronto-asse]');
    if (ca) {
      confronto.asse = ca.getAttribute('data-confronto-asse');
      U6.scrivi('statistiche.confronto', confronto);
      disegnaRiquadro(el('riquadro-confronto'), true).then(function () { rimettiFuoco(el('riquadro-confronto'), '[data-confronto-asse="' + confronto.asse + '"]'); });
    }
  });
  // le schede dei record con le frecce, come ogni tablist
  el('riquadri').addEventListener('keydown', function (e) {
    var s = e.target.closest('[data-scheda-record]');
    if (!s || (e.key !== 'ArrowRight' && e.key !== 'ArrowLeft')) return;
    var tutte = Array.prototype.slice.call(s.parentNode.querySelectorAll('[data-scheda-record]'));
    var i = (tutte.indexOf(s) + (e.key === 'ArrowRight' ? 1 : tutte.length - 1)) % tutte.length;
    e.preventDefault();
    tutte[i].click();
  });
  el('riquadri').addEventListener('change', function (e) {
    var c = e.target.closest('[data-calore]');
    if (c) {
      if (c.getAttribute('data-calore') === 'z') sceltaCalore.z = Math.max(0, Math.min(5, parseInt(c.value, 10) || 0));
      else sceltaCalore.metrica = c.value;
      U6.scrivi('statistiche.calore', sceltaCalore);
      var box = el('calore-box');
      if (box) disegnaCalore(box, larghezzaDi(el('riquadro-viaggi').querySelector('.riquadro-corpo'))).then(function () {
        rimettiFuoco(box.parentNode, '[data-calore="' + c.getAttribute('data-calore') + '"]');
      }, function () { box.innerHTML = '<p class="errore-modulo" role="alert">La mappa di calore non si è potuta leggere: riprovate fra poco.</p>'; });
      return;
    }
    var lb = e.target.closest('[data-livello-battaglie]');
    if (lb) {
      livelloBattaglie = Math.max(0, Math.min(5, parseInt(lb.value, 10) || 0));
      U6.scrivi('statistiche.livello_battaglie', livelloBattaglie);
      if (datiBattaglie) {
        var esito = disegnaMappeBattaglie(datiBattaglie, larghezzaDi(el('riquadro-battaglie').querySelector('.riquadro-corpo')));
        rimettiFuoco(el('riquadro-battaglie'), '[data-livello-battaglie]');
        if (esito) esito.catch(function () {});
      }
      return;
    }
    var cf = e.target.closest('[data-confronta]');
    if (cf) {
      var id = +cf.getAttribute('data-confronta');
      confronto.altre = (confronto.altre || []).filter(function (x) { return x !== id; });
      if (cf.checked) confronto.altre.push(id);
      confronto.altre = confronto.altre.slice(0, 3);
      U6.scrivi('statistiche.confronto', confronto);
      disegnaRiquadro(el('riquadro-confronto'), true).then(function () { rimettiFuoco(el('riquadro-confronto'), '[data-confronta="' + id + '"]'); });
      return;
    }
    var cm = e.target.closest('[data-confronto-misura]');
    if (cm) {
      confronto.misura = cm.value;
      U6.scrivi('statistiche.confronto', confronto);
      disegnaRiquadro(el('riquadro-confronto'), true).then(function () { rimettiFuoco(el('riquadro-confronto'), '[data-confronto-misura]'); });
    }
  });

  // la larghezza in pixel di gioco cambia con la finestra e con la scala: i grafici si ridisegnano
  var attesa = 0;
  var ridimensiona = function () {
    misuraStretti();
    clearTimeout(attesa);
    attesa = setTimeout(function () { disegnaAperti(false); }, 250);
  };
  window.addEventListener('resize', ridimensiona);
  document.addEventListener('u6:preferenze', ridimensiona);
  document.addEventListener('u6:spoiler', function () {
    CON_SPOILER.forEach(function (k) { var d = el('riquadro-' + k); if (d) disegnaRiquadro(d, true); });
  });

  disegnaLettura();
  misuraStretti();
  U6.spoilerPronto().then(carica);
}());
