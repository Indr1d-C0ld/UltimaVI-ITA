// le ore al banco a parole per ogni bottega e regola (verificatore F6.6)
const fs = require('fs');
const vuoto = new Proxy(function () {}, { get: (t, k) => k === 'readyState' ? 'loading' : k === Symbol.toPrimitive ? () => '' : vuoto, apply: () => vuoto, construct: () => vuoto, set: () => true });
global.window = global; global.addEventListener = function () {}; global.removeEventListener = function () {}; global.document = vuoto;
global.localStorage = { getItem() { return null; }, setItem() {} }; global.getComputedStyle = () => ({ getPropertyValue: () => '' });
global.CustomEvent = function () {}; global.matchMedia = () => ({ matches: false, addListener() {}, addEventListener() {} });
eval(fs.readFileSync(process.argv[2], 'utf8'));
const U6 = window.U6, B = U6.Botteghe, pers = {};
JSON.parse(fs.readFileSync(process.argv[3], 'utf8')).forEach(p => { pers[p.id] = p; });
const dati = JSON.parse(fs.readFileSync(process.argv[4], 'utf8')), trova = n => pers[n];
for (const b of dati.botteghe) {
  const p = pers[b.png] || null;
  const d = B.testoOre(B.settimana(b, p, 'dos', trova)), s = B.testoOre(B.settimana(b, p, 'scummvm', trova));
  console.log(b.png, b.nome, '| originale:', d, d === s ? '' : '| SVM: ' + s);
  const c = B.testoCompagnia(b, 'dos', trova), c2 = B.testoCompagnia(b, 'scummvm', trova);
  if (c || c2) console.log('   comp originale:', c, '\n   comp SVM:', c2);
}
