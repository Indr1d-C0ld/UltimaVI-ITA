// prova_strade.mjs: le prove di «Come ci arrivo» (onda 4): assets/strade_calcolo.js, dati/strade.json e dati/porte.json.
//
//   node mappa/strumenti/prova_strade.mjs [--mostra]      esce con 1 se una prova non torna; --mostra scrive i racconti
//
// - la griglia e' ancora quella confrontata col motore: a porte chiuse come all'inizio, ogni casella dice quello che
//   ScummVM ha risposto a map_can_put() sui sei livelli (23 dicembre 2026: 1.374.843 caselle uguali su 1.374.843, tolte
//   le 1.172 che il giocatore puo' aprire, spostare o calare e le 241 con una persona sopra). Se IMPRONTA cambia, il
//   confronto col motore va rifatto (analisi-2026-12-22/onda4/guida: gioco/ e strumenti/confronta_motore.mjs);
// - sedici mete vere, comprese le tre su cui si e' perso chi ha provato il gioco: l'esito, la lunghezza e il racconto.
//   Ogni strada la ripercorre un controllo che non usa la ricerca: passi di una casella, niente muri, niente diagonali
//   fra due ostacoli (Player::moveRelative), in acqua solo se l'esito e' «nave»;
//   Le direzioni contate («a sud per 5 passi, a sud-ovest per 3») si possono seguire alla lettera, senza muri in mezzo;
// - le porte chiuse a chiave e quelle segrete: senza la chiave, o senza averle gia' usate, la risposta e' la stessa e
//   non dice dov'e' l'ostacolo; con la chiave nello zaino, a porta gia' aperta o con lo spoiler «Tutto» la strada c'e';
// - gli oggetti raccolti (togliPresi() di app.js) spariscono dalla carta e dai contenitori, tanti quanti se ne sono presi;
// - ogni porta d'ingresso si raggiunge, e le botteghe che ne hanno una sono di dati/botteghe.json.
import fs from 'fs';
import { createHash } from 'crypto';
import { fileURLToPath } from 'url';

const WEB = fileURLToPath(new URL('../web/', import.meta.url)), MOSTRA = process.argv.includes('--mostra');
const IMPRONTA = 'bbf87b8c6a858b42';
globalThis.self = globalThis;
(0, eval)(fs.readFileSync(WEB + 'assets/strade_calcolo.js', 'utf8'));
const S = globalThis.U6Strade, leggi = (f) => JSON.parse(fs.readFileSync(WEB + 'dati/' + f + '.json', 'utf8'));
const dati = leggi('strade'), porte = leggi('porte'), luoghi = leggi('luoghi'), m = S.apri(dati);
const PONTE = 12, ACQUA = 13, CAMPO = 14, SPOSTABILE = 15, A_CHIAVE = 8, SEGRETA = 10;
let fatte = 0;
const guai = [];
function prova(nome, vero, altro) { fatte++; if (!vero) guai.push(nome + (altro === undefined ? '' : ': ' + altro)); }

// --- la griglia e il motore
const chiuse = new Set(dati.porte.map((p) => S.indice(m, p[0], p[1], p[2])));
const bit = Buffer.alloc(m.g.length);
for (let i = 0; i < m.g.length; i++) bit[i] = S.COSTI[m.g[i]] && m.g[i] !== PONTE && m.g[i] !== SPOSTABILE && !(m.g[i] === 7 && chiuse.has(i)) ? 1 : 0;
const impronta = createHash('sha256').update(bit).digest('hex').slice(0, 16);
prova('la griglia non e\' piu\' quella confrontata col motore', impronta === IMPRONTA, impronta);

// --- il controllo dei passi, che non sa niente della ricerca
function ripercorri(passi, sa, esito) {
  const note = new Map(S.aperture(m, sa)), classe = (x, y, z) => { const i = S.indice(m, x, y, z); return note.has(i) ? note.get(i) : m.g[i]; };
  const libera = (x, y, z) => !!S.COSTI[classe(x, y, z)] || (sa.tutto && classe(x, y, z) === CAMPO) || classe(x, y, z) === ACQUA || !!m.auto[S.indice(m, x, y, z)];
  const salti = new Set(dati.passaggi.map((p) => p.slice(0, 6).join()));
  let acqua = 0;
  for (let k = 1; k < passi.length; k++) {
    const [x0, y0, z0] = passi[k - 1], [x1, y1, z1] = passi[k], dx = x1 - x0, dy = y1 - y0;
    if (z0 !== z1 || Math.abs(dx) > 1 || Math.abs(dy) > 1) {
      // una scala, una grotta o una buca: dal passo di prima, o dalla casella accanto, si arriva qui
      const da = dati.passaggi.some((p) => p[2] === z0 && p[5] === z1 && Math.max(Math.abs(p[0] - x0), Math.abs(p[1] - y0)) <= 1 && Math.max(Math.abs(p[3] - x1), Math.abs(p[4] - y1)) <= 1);
      if (!da) return 'salto al passo ' + k + ' ' + passi[k - 1] + ' -> ' + passi[k];
      continue;
    }
    if (k < passi.length - 1 && !libera(x1, y1, z1)) return 'muro al passo ' + k + ' ' + passi[k] + ' (classe ' + classe(x1, y1, z1) + ')';
    if (dx && dy && !libera(x1, y0, z0) && !libera(x0, y1, z0)) return 'diagonale fra due ostacoli al passo ' + k + ' ' + passi[k];
    if (classe(x1, y1, z1) === ACQUA) acqua++;
  }
  if (esito === 'piedi' && acqua) return acqua + ' caselle d\'acqua in una strada a piedi';
  if (esito === 'nave' && !acqua) return 'per nave, ma senza acqua';
  return '';
}

// --- il racconto alla lettera (rilievo 13 della prova sul campo): «a sud per 5 passi, a sud-ovest per 3» si segue contando i
// passi, senza muri, e porta dove dice la tappa; dove la linea dritta non e' libera si dice «verso». Rende cio' che non torna
const VERSI = { nord: [0, -1], 'nord-est': [1, -1], est: [1, 0], 'sud-est': [1, 1], sud: [0, 1], 'sud-ovest': [-1, 1], ovest: [-1, 0], 'nord-ovest': [-1, -1] };
let contate = 0;
function allaLettera(passi, frasi) {
  const posto = new Map(passi.map((p, k) => [p.join(), k]));
  const libera = (x, y, z) => { const c = m.g[S.indice(m, x, y, z)]; return posto.has([x, y, z].join()) || (S.COSTI[c] > 0 && c !== 7 && c !== PONTE && c !== SPOSTABILE) || c === ACQUA; };
  return frasi.filter((f) => {
    if (!/^(Andate|Proseguite|Fate rotta) a /.test(f.testo)) return false;
    const rette = [...f.testo.split(', poi ')[0].matchAll(/a ((?:nord|sud)(?:-est|-ovest)?|est|ovest) per (circa )?(un passo|uno|[\d.]+)/g)].map((q) => [VERSI[q[1]], /^un/.test(q[3]) ? 1 : +q[3].replace('.', ''), !!q[2]]);
    contate++;
    // «circa»: il numero vero sta entro l'arrotondamento
    return !(rette.length === 1 && rette[0][2] ? [0, 1, -1, 2, -2, 3, -3, 4, -4, 5, -5] : [0]).some((scarto) => {
      const v = rette.map(([d, n]) => [d, n + scarto]);
      let x = f.x - v.reduce((s, [d, n]) => s + d[0] * n, 0), y = f.y - v.reduce((s, [d, n]) => s + d[1] * n, 0);
      return posto.get([x, y, f.z].join()) < posto.get([f.x, f.y, f.z].join()) && v.every(([d, n]) => {
        for (; n > 0; n--, x += d[0], y += d[1]) if (!libera(x + d[0], y + d[1], f.z) || (d[0] && d[1] && !libera(x + d[0], y, f.z) && !libera(x, y + d[1], f.z))) return false;
        return true;
      });
    });
  }).map((f) => f.testo);
}

// --- le mete
const TRONO = [307, 352, 0], FUORI = [307, 395, 0];
const METE = [
  ['la stanza dell\'Avatar', TRONO, [298, 364, 0], 'piedi', [15, 25], /stanza/],
  ['il corpo di guardia', TRONO, [304, 383, 0], 'piedi', [25, 40], /chiave di Lord British/],
  ['la bottega di Efram', TRONO, [353, 402, 0], 'piedi', [100, 160], /porta che guarda a est/],
  ['fuori dal castello', TRONO, FUORI, 'piedi', [35, 60], /ponte/],
  ['rientrare nel castello', FUORI, TRONO, 'piedi', [35, 60], /^(?![^]*(calate il ponte|alzate la sarac))[^]*argano è dall'altra parte/i],
  ['la Zecca', TRONO, [327, 397, 0], 'piedi', [40, 120], /porta/],
  ['la Locanda del Viandante', FUORI, [330, 432, 0], 'piedi', [30, 90], /porta/],
  ['Yew', FUORI, [236, 167, 0], 'piedi', [250, 450], /nord/],
  ['Trinsic', FUORI, [411, 738, 0], 'piedi', [330, 480], /sud/],
  ['Minoc', FUORI, [596, 99, 0], 'piedi', [500, 800], /nord/],
  ['Cove', FUORI, null, 'piedi', [150, 700], /est/],
  ['Mariah al Liceo', TRONO, [886, 444, 0], 'nave', [550, 900], /nave|barca|mare/],
  ['Jhelom', FUORI, [160, 875, 0], 'nave', [450, 800], /nave|barca|mare/],
  ['Skara Brae', FUORI, [84, 515, 0], 'piedi', [250, 400], /ovest/],
  ['Moonglow', FUORI, [931, 530, 0], 'nave', [500, 1000], /nave|barca|mare/],
  ['le Fogne', TRONO, [40, 50, 1], 'nave', [200, 400], /scal|grot|buca|scend/],
];
for (const [nome, da, qui, esito, [min, max], dice] of METE) {
  const l = qui ? null : luoghi.find((v) => v.nome === nome), a = qui || [l.x, l.y, l.z], t = performance.now();
  const r = S.trova(m, { da, a, persona: true, sa: {} }), ms = Math.round(performance.now() - t), n = r.passi.length - 1;
  prova(nome + ', esito', r.esito === esito, r.esito);
  prova(nome + ', lunghezza', n >= min && n <= max, n);
  const male = ripercorri(r.passi, {}, r.esito);
  prova(nome + ', passi', !male, male);
  const frasi = S.racconta(m, r.passi, { luoghi, stanze: porte.stanze, meta: '', nomeMeta: '' }, {}), racconto = frasi.map((f) => f.testo), storte = allaLettera(r.passi, frasi);
  prova(nome + ', direzioni alla lettera', !storte.length, storte.join(' / '));
  prova(nome + ', racconto', racconto.length > 0 && racconto.length <= 14 && dice.test(racconto.join(' ')), racconto.join(' / '));
  prova(nome + ', tempo', ms < 8000, ms + ' ms');
  if (MOSTRA) console.log('\n' + nome + ': ' + r.esito + ', ' + n + ' passi, ' + ms + ' ms\n  ' + racconto.join('\n  '));
}
prova('direzioni contate', contate >= 25, contate);
prova('dov\'e\' gia\'', S.trova(m, { da: TRONO, a: TRONO, sa: {} }).passi.length <= 1);

// --- cio' che non si sa: caselle che si raggiungono solo da una porta chiusa a chiave, o solo da una segreta (Yew, e
// un nascondiglio a est di Britain): [che porta, la porta, la casella dietro]
const CASI = [
  ['chiusa a chiave', [231, 180, 0], [231, 179, 0]],
  ['chiusa a chiave', [239, 180, 0], [239, 179, 0]],
  ['segreta', [218, 164, 0], [218, 165, 0]],
  ['segreta', [582, 344, 0], [582, 343, 0]],
];
const forme = new Set();
for (const [nome, p, a] of CASI) {
  const porta = dati.porte.find((v) => v.slice(0, 3).join() === p.join()), chiave = nome === 'chiusa a chiave';
  prova('porta ' + nome + ' ' + p, porta && porta[3] === (chiave ? A_CHIAVE : SEGRETA));
  if (!porta) continue;
  // la chiave nello zaino della compagnia; la porta gia' usata, come la racconta api.php?azione=strada_stato
  for (const sa of [chiave ? { chiavi: { [porta[5]]: 1 } } : null, S.sapere(m, { aperte: [[...p, chiave ? porta[5] : 0, chiave ? 0 : 1]] })].filter(Boolean)) {
    const prima = S.trova(m, { da: FUORI, a, sa: {} }), dopo = S.trova(m, { da: FUORI, a, sa }), tutto = S.trova(m, { da: FUORI, a, sa: { tutto: true } });
    forme.add(Object.keys(prima).sort().join());
    prova('porta ' + nome + ', prima', prima.esito === 'chiuso' && !ripercorri(prima.passi, {}, 'chiuso'));
    prova('porta ' + nome + ', la strada non passa di li\'', !prima.passi.some((q) => q[0] === p[0] && q[1] === p[1] && q[2] === p[2]));
    prova('porta ' + nome + ', dopo', dopo.esito === 'piedi' && !ripercorri(dopo.passi, sa, 'piedi'));
    prova('porta ' + nome + ', con «Tutto»', tutto.esito === 'piedi' && !ripercorri(tutto.passi, { tutto: true }, 'piedi'));
    const detto = S.racconta(m, prima.passi, { luoghi, stanze: porte.stanze, meta: '', nomeMeta: '' }, {}).map((f) => f.testo).join(' ');
    prova('porta ' + nome + ', il racconto tace', !/chiave|segret|nascost|magic/i.test(detto), detto);
    if (MOSTRA) console.log('\nporta ' + nome + ' ' + p + ' -> ' + a + ': prima ' + prima.passi.length + ', dopo ' + dopo.passi.length + ' passi');
  }
}
prova('chiave e segreto rispondono allo stesso modo', forme.size === 1, [...forme].join(' | '));

// --- dopo la revisione dell'onda 4 (rilievi 1, 8, 9 e 10)
const strade = fs.readFileSync(WEB + 'assets/strade.js', 'utf8');
// una funzione di strade.js da sola, con cio' che le serve intorno
function daSola(nome, intorno) {
  const i = strade.indexOf('    function ' + nome + '('), f = strade.slice(i, strade.indexOf('\n    }\n', i) + 6);
  return new Function(...Object.keys(intorno), f + ' return ' + nome + ';')(...Object.values(intorno));
}
const avviso = (r, z, spoiler) => daSola('avviso', { c: { spoiler: () => spoiler }, meta: { z } })(r);
const luogo = (en) => { const l = luoghi.find((x) => x.en === en); return [l.x, l.y, l.z]; };
// i campi di energia: chi li attraversa lo sente dire, e quelli elettrici hanno un interruttore, non una magia
prova('i campi della carta', dati.campi.length === 56 && dati.campi.every((c) => m.g[S.indice(m, c[0], c[1], c[2])] === CAMPO), dati.campi.length);
prova('i campi elettrici hanno il loro interruttore', dati.campi.filter((c) => c[3]).length === 13 && dati.campi.every((c) => !c[3] || dati.leve.some((l) => l[4] && l[3] === c[3] && l[2] === c[2])));
for (const [nome, a, persona] of [['la Biblioteca del Lycaeum', [891, 436, 0]], ['la Tomba dei Re', [127, 9, 4]], ['la Camera Librum', [118, 182, 5]], ['la Camera Umana', [136, 182, 5]],
  ['la Camera del Vortice', [127, 194, 5]], ['Penumbra', [922, 502, 0], 1], ['Nicodemus', [334, 203, 0], 1], ['Sutek', [787, 939, 0], 1], ['Tira e Molla', [195, 244, 2], 1], ['Gorn', [195, 236, 4], 1]]) {
  const sa = { tutto: true }, r = S.trova(m, { da: TRONO, a, persona: !!persona, sa }), male = ripercorri(r.passi, sa, r.esito);
  const qui = r.passi.map((p) => dati.campi.find((c) => c[0] === p[0] && c[1] === p[1] && c[2] === p[2])).filter(Boolean);
  const detto = S.racconta(m, r.passi, { luoghi, stanze: porte.stanze, meta: '', nomeMeta: '' }, sa).map((f) => f.testo).join('\n');
  prova(nome + ', passa da un campo', qui.length > 0 && !male, male || r.esito);
  prova(nome + ', lo dice', (detto.match(/«Dissolvi campo»/g) || []).length === qui.filter((c) => !c[3]).length &&
    (detto.match(/campo elettrico: lo spegne l'interruttore/g) || []).length === qui.filter((c) => c[3]).length, detto);
  if (MOSTRA) console.log('\n' + nome + ' (campi): ' + detto.split('\n').filter((f) => /campo/i.test(f)).join('\n  '));
}
// un interruttore gia' usato: il campo e' spento; usato due volte, e' di nuovo acceso ma si sa come fare
{
  const c = dati.campi.find((x) => x[3] === 105), una = S.sapere(m, { leve: [[105, 4, 1]] }), due = S.sapere(m, { leve: [[105, 4, 2]] }), i = S.indice(m, c[0], c[1], c[2]);
  prova('interruttore usato', una.leve['105,4'] && una.spenti['105,4'] && due.leve['105,4'] && !due.spenti['105,4'] && !S.sapere(m, { leve: [[999, 4, 1]] }).leve['999,4']);
  prova('interruttore usato, si passa', [una, due].every((sa) => S.aperture(m, sa).some((v) => v[0] === i)) && !S.aperture(m, {}).some((v) => v[0] === i));
}
// ne' a piedi ne' per mare: che cosa serve lo dice la meta, non una frase per tutte
{
  const tempio = luogo('Temple of Singularity'), spirito = luogo('Spirituality'), va = (da, a) => S.trova(m, { da, a, sa: {} });
  const t = va(TRONO, tempio), s = va(TRONO, spirito), f = va(spirito, TRONO), ff = va(spirito, tempio);
  prova('il Tempio della Singolarita\': solo in mongolfiera', t.esito === 'aria' && !t.portale && !t.isolata && /solo in mongolfiera\.$/.test(avviso(t, 5, 2)) && !/portale/.test(avviso(t, 5, 1) + avviso(t, 5, 2)), avviso(t, 5, 2));
  prova('il Santuario della Spiritualita\': solo con un portale', s.esito === 'aria' && s.portale && !s.isolata && /portale/.test(avviso(s, 1, 1)) && !/mongolfiera|aria/.test(avviso(s, 1, 1) + avviso(s, 1, 2)), avviso(s, 1, 2));
  prova('dal Santuario della Spiritualita\' si esce con un portale', f.esito === 'aria' && f.portale && f.isolata && /non si esce/.test(avviso(f, 0, 2)), avviso(f, 0, 2));
  prova('dal Santuario al Tempio', ff.esito === 'aria' && !ff.portale && /mongolfiera/.test(avviso(ff, 5, 2)), avviso(ff, 5, 2));
  prova('con «Nessuno» non si dice che cosa serve', [avviso(t, 5, 0), avviso(s, 1, 0), avviso(f, 0, 0)].every((x) => !/portale|mongolfiera|aria|Sfera/.test(x)));
  if (MOSTRA) console.log('\n' + [t, s, f, ff].map((r, i) => avviso(r, [5, 1, 0, 5][i], 2)).join('\n'));
}
// «serve una barca»: a Jhelom e alla Grotta di Heftimus si va anche a piedi, da sotto terra
for (const en of ['Jhelom', 'Heftimus\'s']) {
  const a = luogo(en), r = S.trova(m, { da: TRONO, a, sa: {} }), t = S.trova(m, { da: TRONO, a, sa: { tutto: true } });
  prova(en + ', per nave ma non «a piedi non ci si arriva»', r.esito === 'nave' && /^Per le strade in superficie non ci si arriva a piedi: serve una barca/.test(avviso(r, 0, 1)), avviso(r, 0, 1));
  prova(en + ', con «Tutto» a piedi', t.esito === 'piedi' && !ripercorri(t.passi, { tutto: true }, 'piedi') && t.passi.some((p) => p[2] > 0), t.esito);
}
// e la frase e' vera per ogni meta della superficie: dove si va per mare, all'aperto a piedi non si arriva neppure con tutto aperto
{
  const mete = luoghi.map((l) => [l.x, l.y, l.z]).concat(porte.stanze.map((s) => s.punto), leggi('personaggi').filter((p) => p.nome).map((p) => [p.x, p.y, p.z])).filter((p) => p[2] === 0);
  const giro = (sa, nave) => {
    const via = S.aperture(m, sa).map((v) => { const prima = m.g[v[0]]; m.g[v[0]] = v[1]; return [v[0], prima]; });
    S.ricerca(m, S.indice(m, ...FUORI), S.indice(m, 0, 0, 0), { nave, campi: !!sa.tutto, scendi: false, raggio: -1 });
    const si = new Set(mete.filter((p) => m.costo[S.indice(m, ...p)] >= 0).map(String));
    via.reverse().forEach((v) => { m.g[v[0]] = v[1]; });
    return si;
  };
  const piedi = giro({}, false), nave = giro({}, true), tutto = giro({ tutto: true }, false), bugie = mete.map(String).filter((p) => nave.has(p) && !piedi.has(p) && tutto.has(p));
  prova('«in superficie non ci si arriva a piedi» e\' vero dappertutto', nave.size > piedi.size && !bugie.length, nave.size + ' ' + piedi.size + ' ' + bugie.join(' '));
}
// la guida del pellegrino e' per chi comincia: dalla sala del trono, senza sapere niente, a ogni sua meta si arriva a piedi, e
// anche a ogni punto di «Mostratemelo» che non ne ha una (se la meta e' una bottega, il banco)
for (const v of leggi('guida').voci) {
  const [t, k] = (v.meta || '').split(':'), b = t === 'bottega' && leggi('personaggi').find((p) => p.id === +k);
  const mete = t === 'stanza' ? [porte.stanze.find((s) => s.id === k).punto] : t === 'punto' ? [k.split(',').map(Number)] : b ? [[b.x, b.y, b.z], [v.punto.x, v.punto.y, v.punto.z]] : [[v.punto.x, v.punto.y, v.punto.z]];
  for (const a of mete) {
    const r = S.trova(m, { da: TRONO, a, persona: a === mete[0] && !!b, sa: {} });
    prova('la guida, «' + v.id + '» ' + a, r.esito === 'piedi' && !ripercorri(r.passi, {}, 'piedi'), r.esito);
  }
}
// il luogo di una persona: la regola di tutto il sito. Chi pranza al castello non sta nelle Fogne, che sono li' accanto
{
  const comune = fs.readFileSync(WEB + 'assets/comune.js', 'utf8'), da = comune.indexOf('  var BOTTEGA_CITTA_EN'), a = comune.indexOf('\n  }\n', comune.indexOf('  function bottegaLuogoDi(')) + 5;
  const luogoDi = new Function(comune.slice(da, a) + ' return bottegaLuogoDi;')(), luoghiEn = Object.fromEntries(luoghi.map((l) => [l.en, l]));
  const zona = (p, velo) => daSola('zona', { U6: { Botteghe: { luogoDi } }, c: { luoghiEn, velata: () => velo } })({ x: p[0], y: p[1], z: p[2] });
  prova('il luogo di una persona', zona([298, 372, 0], false) === 'Castello di Lord British' && zona(luogo('Moonglow'), false) === 'Moonglow' && zona(luogo('Moonglow'), true) === '',
    zona([298, 372, 0], false) + ' ' + zona(luogo('Moonglow'), false));
}
// il velo: prima di decidere se una meta si puo' dire si aspetta che abbia letto la carta esplorata; le mete della guida no
{
  const giro = async (chiave, letto) => {
    const diario = [], c = { velo: () => { diario.push('chiede'); return new Promise((si) => setTimeout(() => { diario.push('letto'); si(letto); }, 20)); }, apri() {} };
    const stato = new Function('c', 'metaDi', 'chiedi', 'disegna', 'scrivi', 'window', 'var numero = 0, meta = null, risposta, tappaScelta, guasto, centrare, cercoMeta;' +
      strade.slice(strade.indexOf('    function verso('), strade.indexOf('\n    }\n', strade.indexOf('    function verso(')) + 6) + ' return { verso: verso, com: function () { return { meta: meta, guasto: guasto, cerco: cercoMeta }; } };')(
      c, (k) => { diario.push('meta'); return Promise.resolve(k === 'png:9' ? { negata: 'non lo dico' } : { nome: k }); }, () => diario.push('strada'), () => {}, () => {}, {});
    stato.verso(chiave);
    await new Promise((si) => setTimeout(si, 60));
    return diario.join() + '|' + (stato.com().guasto || '') + '|' + stato.com().cerco;
  };
  for (const [nome, k, letto, atteso] of [['aspetta il velo', 'luogo:Yew', true, 'chiede,letto,meta,strada||false'], ['la guida non aspetta', 'guida:oro', true, 'meta,strada||false'],
    ['velo illeggibile', 'luogo:Yew', false, 'chiede,letto|Il sito non risponde: riprovate fra poco.|false'], ['meta negata', 'png:9', true, 'chiede,letto,meta|non lo dico|false']]) {
    const e = await giro(k, letto);
    prova('verso(), ' + nome, e === atteso, e);
  }
}

// --- le porte d'ingresso e le botteghe: una ricerca sola da Britain, per mare e con tutto aperto, le raggiunge tutte
for (const [i, c] of S.aperture(m, { tutto: true })) m.g[i] = c;
S.ricerca(m, S.indice(m, ...FUORI), S.indice(m, 0, 0, 0), { nave: true, campi: true, scendi: true, raggio: -1 });
const isolate = porte.porte.filter((p) => m.costo[S.indice(m, p[0], p[1], p[2])] < 0);
prova('porte d\'ingresso che non si raggiungono', !isolate.length, isolate.map((p) => p.slice(0, 3).join(',')).join(' '));
const note = new Set(leggi('botteghe').botteghe.map((b) => String(b.png)));
prova('le botteghe con la porta', Object.keys(porte.botteghe).length >= 60 && Object.keys(porte.botteghe).every((k) => note.has(k)));

// --- gli oggetti raccolti: togliPresi() di app.js, da sola, su un forziere e su cio' che gli sta accanto
{
  const app = fs.readFileSync(WEB + 'assets/app.js', 'utf8'), pezzo = (n) => app.slice(app.indexOf('  function ' + n + '('), app.indexOf('\n  }\n', app.indexOf('  function ' + n + '(')) + 5);
  const riga = app.match(/  function quantiDi\(o\) \{.*\}\n/)[0];
  const carta = () => ({ oggetti: { 0: [{ o: 57, x: 3, y: 3 }, { o: 90, x: 5, y: 5, q: 2 }, { o: 98, x: 5, y: 5, dentro: [{ o: 90, q: 6 }, { o: 275 }, { o: 188, dentro: [{ o: 65, q: 8 }] }] }, { o: 188, x: 6, y: 6, dentro: [{ o: 65, q: 10 }] }] } });
  const dopo = (lista) => {
    const d = carta();
    const q = new Function('dati', 'presi', riga + pezzo('togliPresi') + ' togliPresi(0); togliPresi(0); return quantiDi;')(d, { lista });
    const l = d.oggetti[0], f = l[2].dentro;
    return [l[0], l[1], l[2], l[3], f[0], f[1], f[2], f[2].dentro[0], l[3].dentro[0]].map(q).join();
  };
  const PRIMA = '1,2,1,1,6,1,1,8,10';
  for (const [nome, lista, atteso] of [
    ['niente', [], PRIMA],
    ['un oggetto da terra', [[57, 3, 3, 0, 1, 0]], '0,2,1,1,6,1,1,8,10'],
    ['un altro livello', [[57, 3, 3, 1, 1, 0]], PRIMA],
    ['quattro torce dal forziere', [[90, 5, 5, 0, 4, 98]], '1,2,1,1,2,1,1,8,10'],
    ['frugando: prima quelle a terra, poi quelle del forziere', [[90, 5, 5, 0, 3, 0]], '1,0,1,1,5,1,1,8,10'],
    ['dalla borsa che sta nel forziere', [[65, 5, 5, 0, 3, 188]], '1,2,1,1,6,1,1,5,10'],
    ['la borsa intera', [[188, 6, 6, 0, 1, 0]], '1,2,1,0,6,1,1,8,10'],
    ['piu\' di quante ce n\'erano', [[275, 5, 5, 0, 9, 98]], '1,2,1,1,6,0,1,8,10'],
  ]) prova('oggetti raccolti, ' + nome, dopo(lista) === atteso, dopo(lista));
  // l'armadietto di 122,188 (revisione, 17): una pozione verde, una bianca e una nera, riconosciute dal fotogramma
  const vere = leggi('oggetti_0').filter((o) => o.x === 122 && o.y === 188), restano = (lista) => {
    const l = structuredClone(vere), q = new Function('dati', 'presi', riga + pezzo('togliPresi') + ' togliPresi(0); return quantiDi;')({ oggetti: { 0: l } }, { lista });
    return l[0].dentro.filter((o) => q(o) > 0).map((o) => o.n.replace('pozione ', '')).join();
  };
  const pozione = (n) => vere[0].dentro.find((o) => o.n === 'pozione ' + n).f;
  for (const [nome, lista, atteso] of [
    ['presa la nera', [[275, 122, 188, 0, 1, 192, pozione('nera')]], 'verde,bianca'],
    ['presa la bianca, frugando', [[275, 122, 188, 0, 1, 0, pozione('bianca')]], 'verde,nera'],
    ['prese la verde e la nera', [[275, 122, 188, 0, 1, 192, pozione('nera')], [275, 122, 188, 0, 1, 192, pozione('verde')]], 'bianca'],
    ['un colore che li\' non c\'era', [[275, 122, 188, 0, 1, 192, 99]], 'bianca,nera'],
  ]) prova('pozioni, ' + nome, restano(lista) === atteso, restano(lista));
  const miste = [0, 1, 2, 3, 4, 5].flatMap((z) => leggi('oggetti_' + z)).filter((o) => o.dentro && new Set(o.dentro.filter((x) => x.o === 275).map((x) => x.n)).size > 1);
  // le coperture (revisione dal vivo, 4): la casella senza l'oggetto si mette solo se di quell'oggetto non resta niente, e ogni
  // posto di coperture.json e' un oggetto che la', o nella casella accanto se e' doppio, c'e'
  const cop = leggi('coperture'), oggetti = [0, 1, 2, 3, 4, 5].map((z) => leggi('oggetti_' + z)), copri = (z, lista) =>
    new Function('dati', 'presi', 'voci', riga + pezzo('togliPresi') + pezzo('toppe') + ' togliPresi(' + z + '); return toppe(voci, dati.oggetti[' + z + ']);')(
      { oggetti: { [z]: structuredClone(oggetti[z]) } }, { lista }, cop.livelli[z]);
  const voce = (x, y) => cop.livelli[0].find((v) => v[0] === x && v[1] === y), dove = (l) => l.map((c) => [c.x, c.y, c.t].join()).join(' ');
  const due = cop.livelli[0].find((v) => v[2].length === 2 && v[2].every((i) => !(oggetti[0][i].q > 1)) && oggetti[0][v[2][0]].o !== oggetti[0][v[2][1]].o);
  const mucchio = cop.livelli.flatMap((l, z) => l.map((v) => [z, v])).find(([z, v]) => v[2].length === 1 && oggetti[z][v[2][0]].q > 2);
  const preso = (z, i, n) => [oggetti[z][i].o, oggetti[z][i].x, oggetti[z][i].y, z, n, 0];
  for (const [nome, z, lista, atteso] of [
    ['niente di preso', 0, [], ''],
    ['il libro della stanza dell\'Avatar', 0, [preso(0, voce(300, 367)[2][0], 1)], '300,367,' + voce(300, 367)[3][0]],
    ['uno di due sullo stesso tavolo', 0, [preso(0, due[2][1], 1)], [due[0], due[1], due[3][1]].join()],
    ['tutti e due', 0, due[2].map((i) => preso(0, i, 1)), [due[0], due[1], due[3][2]].join()],
    ['un mucchio non finito', mucchio[0], [preso(mucchio[0], mucchio[1][2][0], 1)], ''],
    ['il mucchio intero', mucchio[0], [preso(mucchio[0], mucchio[1][2][0], 99)], [mucchio[1][0], mucchio[1][1], mucchio[1][3][0]].join()],
  ]) prova('coperture, ' + nome, dove(copri(z, lista)) === atteso, dove(copri(z, lista)) + ' invece di ' + atteso);
  const quante = cop.foglio[0] * cop.foglio[1];
  prova('coperture, ogni voce torna con gli oggetti', cop.livelli.every((l, z) => l.every((v) => v[3].length === (1 << v[2].length) - 1 && v[3].every((t) => t >= 0 && t < quante) &&
    v[2].every((i) => { const o = oggetti[z][i]; return o && o.x - v[0] >= 0 && o.x - v[0] <= 1 && o.y - v[1] >= 0 && o.y - v[1] <= 1; }))));
  prova('pozioni diverse insieme hanno tutte il fotogramma', miste.length === 8 && miste.every((o) => o.dentro.every((x) => x.o !== 275 || Number.isInteger(x.f))), miste.length);
}

if (guai.length) { console.log(guai.join('\n') + '\n' + guai.length + ' prove su ' + fatte + ' non tornano'); process.exit(1); }
console.log('strade: ' + fatte + ' prove su ' + fatte + ', ' + METE.length + ' mete');
