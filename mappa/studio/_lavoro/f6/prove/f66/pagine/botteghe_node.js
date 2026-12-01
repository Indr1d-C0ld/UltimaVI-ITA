// F6.6, le pagine delle botteghe (9/10/2026): U6.Botteghe di mappa/web/assets/comune.js eseguito com'e', con un DOM
// finto (come f6/prove/f64/sito/agenda_node.js: il documento resta 'loading', la pagina non parte).
//   node botteghe_node.js COMUNE.js PERSONAGGI.json BOTTEGHE.json [prove|settimane]
// prove: i controlli della regola (le ore al banco, il cambio, lo spoiler, i prezzi), con l'esito in fondo;
// settimane: per ogni bottega e regola le 168 ore aperta/chiusa, in JSON (per confrontarle con un conto fatto a parte).
const fs = require('fs');
const vuoto = new Proxy(function () {}, {
  get: (t, k) => k === 'readyState' ? 'loading' : k === Symbol.toPrimitive ? () => '' : vuoto,
  apply: () => vuoto, construct: () => vuoto, set: () => true
});
global.window = global;
global.addEventListener = function () {};
global.removeEventListener = function () {};
global.document = vuoto;
global.localStorage = { getItem() { return null; }, setItem() {} };
global.getComputedStyle = () => ({ getPropertyValue: () => '' });
global.CustomEvent = function () {};
global.matchMedia = () => ({ matches: false, addListener() {}, addEventListener() {} });
eval(fs.readFileSync(process.argv[2], 'utf8'));
const U6 = window.U6, B = U6.Botteghe;
const pers = {};
JSON.parse(fs.readFileSync(process.argv[3], 'utf8')).forEach(p => { pers[p.id] = p; });
const dati = JSON.parse(fs.readFileSync(process.argv[4], 'utf8'));
const trova = n => pers[n];
const modo = process.argv[5] || 'prove';
if (modo === 'settimane') {
  const out = {};
  for (const b of dati.botteghe) for (const r of ['dos', 'scummvm']) {
    const s = B.settimana(b, pers[b.png] || null, r, trova);
    out[b.png + ' ' + r] = { aperta: s.aperta.map(Number).join(''), lavoro: s.lavoro.map(Number).join('') };
  }
  process.stdout.write(JSON.stringify(out));
  process.exit(0);
}
let n = 0, no = 0;
function ok(c, t) { n++; if (!c) no++; console.log((c ? 'ok  ' : 'NO  ') + t); }
const per = {}; dati.botteghe.forEach(b => { per[b.png] = b; });
function adesso(png, ora, g, regola, stato) { return B.adesso(per[png], pers[png], { ora, settimana: g, regola }, trova, stato); }
// Anya: lavora dalle 8 all'1 (144), dorme dalle 2
ok(B.testoOre(B.settimana(per[15], pers[15], 'dos', trova)) === 'ogni giorno dalle 8 all\'una', 'Anya: ' + B.testoOre(B.settimana(per[15], pers[15], 'dos', trova)));
let r = adesso(15, 10, 4, 'dos');
ok(r.aperta && B.testoCambio(r) === 'chiude all\'una', 'Anya alle 10: aperta, ' + B.testoCambio(r));
r = adesso(15, 3, 4, 'dos');
ok(!r.aperta && B.testoCambio(r) === 'apre alle 8' && r.dove.x === 379 && r.dove.y === 406, 'Anya alle 3: chiusa, ' + B.testoCambio(r) + ', banco ' + JSON.stringify(r.dove));
r = adesso(15, 1, 4, 'dos');
ok(!r.aperta, 'Anya all\'1: chiusa (fa altro, 146)');
// Dr Cat: Taynith il 5º giorno alle 20 (DOS); in ScummVM ogni giorno
if (per[110]) {
  const dos = B.settimana(per[110], pers[110], 'dos', trova), svm = B.settimana(per[110], pers[110], 'scummvm', trova);
  ok(B.testoOre(dos) === 'ogni giorno dalle 11 alle 20 e dalle 23 all\'una', 'Dr Cat, ore al banco: ' + B.testoOre(dos));
  const cd = dos.compagnia.filter(Boolean).length, cs = svm.compagnia.filter(Boolean).length;
  ok(cd > 0 && cs > cd, 'Dr Cat: Taynith vicina ' + cd + ' ore nell'originale, ' + cs + ' in ScummVM');
  r = adesso(110, 23, 5, 'dos');
  ok(!r.aperta && r.compagnia && r.compagnia.nome === 'Taynith', 'Dr Cat alle 23 del 5º, originale: chiuso secondo l\'agenda (' + (r.compagnia && r.compagnia.nome) + '), ' + B.testoCambio(r));
  r = adesso(110, 23, 3, 'dos');
  ok(r.aperta, 'Dr Cat alle 23 del 3º, originale: aperto');
  r = adesso(110, 23, 3, 'scummvm');
  ok(!r.aperta && r.compagnia, 'Dr Cat alle 23 del 3º, ScummVM: chiuso secondo l\'agenda');
  console.log('     ' + B.testoCompagnia(per[110], 'dos', trova));
  console.log('     ' + B.testoCompagnia(per[110], 'scummvm', trova));
}
// Le'nard sveglio: dalle 6 alle 19
ok(B.testoOre(B.settimana(per[55], pers[55], 'dos', trova)) === 'ogni giorno dalle 6 alle 19', 'Le\'nard: ' + B.testoOre(B.settimana(per[55], pers[55], 'dos', trova)));
// Taynith (se e' una bottega): nell'originale si sposta col giorno
if (per[136]) {
  r = adesso(136, 13, 3, 'dos');
  console.log('     Taynith alle 13 del 3º, originale: ' + (r.aperta ? 'aperta' : 'chiusa') + ' a ' + JSON.stringify(r.dove) + ', ' + B.testoCambio(r));
  r = adesso(136, 13, 3, 'scummvm');
  console.log('     Taynith alle 13 del 3º, ScummVM: ' + (r.aperta ? 'aperta' : 'chiusa') + ' a ' + JSON.stringify(r.dove) + ', ' + B.testoCambio(r));
}
// lo spoiler
const noto = n => n === 15, fatto = m => m === 'gilda_ladri/membro';
const anya = per[15], budo = per[115];
ok(B.vista(anya, 0, noto, fatto) === 'piena' && B.vista(per[16], 0, noto, fatto) === 'anonima', 'livello 0: Anya (incontrata) piena, Gwenneth anonima');
ok(B.vista(per[16], 1, noto, fatto) === 'piena', 'livello 1: Gwenneth piena');
if (per[110] && per[110].spoiler) {
  ok(B.vista(per[110], 1, noto, () => false) === 'velata' && B.vista(per[110], 1, noto, m => m === 'libro_snilwit') === 'piena', 'Dr Cat di livello 1: velata, piena con la missione');
  ok(B.vista(per[110], 0, noto, () => false) === 'nascosta', 'Dr Cat di livello 1, con «Nessuno» e non incontrato: nascosta');
}
const tib = per[26];
const v0 = B.voci(tib, 0, fatto), v1 = B.voci(tib, 1, fatto), v2 = B.voci(tib, 2, fatto);
ok(v2.voci.length === tib.voci.length && v2.nascoste === 0, 'Tiberius con «Tutto»: ' + v2.voci.length + ' voci');
ok(v0.nascoste >= v1.nascoste && v1.nascoste >= v2.nascoste, 'Tiberius: nascoste ' + v1.nascoste + ' con «Prudente», ' + v0.nascoste + ' con «Nessuno»');
if (budo) {
  const vb = B.voci(budo, 1, () => false), vb2 = B.voci(budo, 1, fatto);
  console.log('     Budo, Prudente, senza il passo: ' + vb.voci.map(x => x.modo).join(',') + ' nascoste ' + vb.nascoste);
  console.log('     Budo, Prudente, col passo: ' + vb2.voci.map(x => x.modo + ' ' + B.note(x.v, 1, fatto).join('; ')).slice(0, 2).join(' | '));
}
// prezzi
const lenard = per[55].voci.filter(v => v.prezzi)[0];
ok(B.cifra(lenard) === '30' && B.note(lenard, 1, fatto).join(';').indexOf('si contratta') >= 0 && B.note(lenard, 2, fatto).join(';').indexOf('21') >= 0,
  'Le\'nard: «30», contrattabile; con «Tutto» fino a 21');
ok(B.unitario(lenard, true) === 21 && B.unitario(lenard, false) === 30, 'Le\'nard: al pezzo 30, con «Tutto» 21');
console.log('     ' + per[15].voci.map(v => B.cosa(v) + ' ' + B.cifra(v) + ' [' + B.note(v, 1, fatto).join('; ') + ']').join(' | '));
console.log('     ' + per[26].voci.map(v => B.cosa(v) + ' ' + B.cifra(v) + ' [' + B.note(v, 2, fatto).join('; ') + ']').join(' | '));
// la settimana in un giro e voce per voce: uguali
let diversi = 0;
for (const b of dati.botteghe) {
  const p = pers[b.png];
  if (!p || !p.agenda) continue;
  for (const regola of ['dos', 'scummvm']) {
    const s = B.settimana(b, p, regola, trova);
    for (let g = 1; g <= 7; g++) for (let h = 0; h < 24; h++) {
      if (s.voci[(g - 1) * 24 + h] !== U6.Agenda.voce(p.agenda, h, g, regola)) diversi++;
    }
  }
}
ok(diversi === 0, 'la settimana in un giro e U6.Agenda.voce ora per ora: ' + diversi + ' ore diverse');
// il contesto da api.php?azione=personaggi
const c = B.contesto({ partita: 3, partite: [{ id: 3, motore: 'ScummVM', avatar: 'Prova' }], conosciuti: [15], compagni: [], flag: [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1],
  passi: [{ quest: 'gilda_ladri', passo: 'cintura' }], spunte: [], stato: { motore: 'ScummVM' } });
ok(c.noto(15) && c.noto(16) && !c.noto(17) && c.noto(2) && c.fatto('gilda_ladri') && c.fatto('gilda_ladri/cintura') && !c.fatto('gilda_ladri/membro') && c.motore === 'ScummVM',
  'contesto: conosciuti, bit 0, sempre noti, passi e missioni, motore');
console.log('\n' + n + ' controlli, ' + no + ' non tornano');
process.exit(no ? 1 : 0);
