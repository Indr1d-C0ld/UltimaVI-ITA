// F6.6, verificatore: le ore al banco delle pagine (U6.Botteghe.settimana di comune.js, dall'agenda) contro le fasce
// «banco» e «banco_scummvm» che il generatore scrive in botteghe.json (dall'agenda, con la regola dell'originale e di ScummVM).
// Due conti fatti da mani diverse: dove non tornano, uno dei due sbaglia.
//   node incrocio_ore.js COMUNE.js PERSONAGGI.json BOTTEGHE.json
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

// le fasce in 168 ore: [da, a) con a < da (o a == da) oltre la mezzanotte; giorno/giorno_a/giorni per le agende col giorno
function fasce168(fasce) {
  const v = new Array(168).fill(false);
  for (const f of fasce || []) {
    const giorni = f.giorni ? f.giorni : f.giorno ? [f.giorno] : [1, 2, 3, 4, 5, 6, 7];
    for (const g of giorni) {
      const i0 = (g - 1) * 24 + f.da;
      let fine;
      if (f.giorno_a) {
        let gg = f.giorno_a - g; if (gg <= 0) gg += 7;
        fine = (g - 1) * 24 + gg * 24 + f.a;
      } else {
        let durata = f.a - f.da; if (durata <= 0) durata += 24;
        fine = i0 + durata;
      }
      for (let i = i0; i < fine; i++) v[i % 168] = true;
    }
  }
  return v;
}
let diverse = 0;
const righe = [];
for (const b of dati.botteghe) {
  const p = pers[b.png] || null;
  for (const r of ['dos', 'scummvm']) {
    const s = B.settimana(b, p, r, trova);
    const f = r === 'scummvm' && b.banco_scummvm ? b.banco_scummvm : b.banco;
    const g = fasce168(f);
    const ore = [];
    for (let i = 0; i < 168; i++) if (s.lavoro[i] !== g[i]) ore.push(i);
    if (ore.length) {
      diverse++;
      const fmt = i => 'g' + (Math.floor(i / 24) + 1) + 'h' + (i % 24);
      righe.push(b.png + ' ' + b.nome + ' [' + r + '] ' + ore.length + ' ore diverse: ' + ore.slice(0, 12).map(i => fmt(i) + (s.lavoro[i] ? ' pagina=aperta' : ' pagina=chiusa')).join(', ') +
        '\n    pagina: ' + B.testoOre(s) + '\n    fasce: ' + JSON.stringify(f));
    }
  }
}
console.log(righe.join('\n'));
console.log('\n' + dati.botteghe.length + ' botteghe x 2 regole, ' + diverse + ' con ore diverse');
