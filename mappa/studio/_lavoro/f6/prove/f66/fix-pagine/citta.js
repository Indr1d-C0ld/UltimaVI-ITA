const fs = require('fs');
const vuoto = new Proxy(function () {}, { get: (t, k) => k === 'readyState' ? 'loading' : k === Symbol.toPrimitive ? () => '' : vuoto, apply: () => vuoto, construct: () => vuoto, set: () => true });
global.window = global; global.addEventListener = function () {}; global.removeEventListener = function () {}; global.document = vuoto;
global.localStorage = { getItem() { return null; }, setItem() {} }; global.getComputedStyle = () => ({ getPropertyValue: () => '' });
global.CustomEvent = function () {}; global.matchMedia = () => ({ matches: false, addListener() {}, addEventListener() {} });
const W='/data/claude/ultima6/mappa/web/';
eval(fs.readFileSync(W+'assets/comune.js', 'utf8'));
const U6 = window.U6, B = U6.Botteghe, pers = {};
JSON.parse(fs.readFileSync(W+'dati/personaggi.json', 'utf8')).forEach(p => { pers[p.id] = p; });
const dati = JSON.parse(fs.readFileSync(W+'dati/botteghe.json', 'utf8')), trova = n => pers[n], luoghi=JSON.parse(fs.readFileSync(W+'dati/luoghi.json','utf8'));
const cittaDati=new Set(dati.botteghe.map(b=>b.citta)), nomiLuoghi=new Set(luoghi.map(l=>l.nome));
console.log('citta delle botteghe che non sono nomi di luoghi.json:', [...cittaDati].filter(c=>!nomiLuoghi.has(c)));
for (const r of ['dos','scummvm']) for (const b of dati.botteghe) {
  const g = B.giro(b, pers[b.png]||null, r, trova, luoghi);
  if (g.length===1 && g[0].nome!==b.citta) console.log(r, b.png, b.nome, b.citta, '->', g[0].nome);
}
