// F6.4 (9/10/2026): la regola delle agende del sito, eseguita com'e'. Carica mappa/web/assets/comune.js con un DOM
// finto (un Proxy che assorbe tutto, il documento ancora 'loading' perche' la pagina non parta) e stampa in JSON
// U6.Agenda.voce(agenda, ora, giorno, regola) per ogni PNG di personaggi.json con un'agenda, a ogni ora dei sette
// giorni, con la regola 'dos' e 'scummvm'. Il banco del cronista (gruppo F6.4, karina_coi_giorni) lo confronta con
// agenda_voce() di dati_f64.py, che scrive gli indizi di Karina.
//   node agenda_node.js mappa/web/assets/comune.js mappa/web/dati/personaggi.json > voci.json
const fs = require('fs');
const vuoto = new Proxy(function () {}, {
  get: (t, k) => k === 'readyState' ? 'loading' : k === Symbol.toPrimitive ? () => '' : vuoto,
  apply: () => vuoto, construct: () => vuoto, set: () => true
});
global.window = global;
global.addEventListener = function () {};
global.removeEventListener = function () {};
global.setTimeout = global.setTimeout;
global.document = vuoto;
global.localStorage = { getItem() { return null; }, setItem() {} };
global.getComputedStyle = () => ({ getPropertyValue: () => '' });
global.CustomEvent = function () {};
global.matchMedia = () => ({ matches: false, addListener() {}, addEventListener() {} });
eval(fs.readFileSync(process.argv[2], 'utf8'));
const pers = JSON.parse(fs.readFileSync(process.argv[3], 'utf8'));
const out = {};
for (const p of pers) {
  if (!p.agenda || !p.agenda.length) continue;
  const r = {};
  for (const regola of ['dos', 'scummvm'])
    for (let g = 1; g <= 7; g++)
      for (let h = 0; h < 24; h++) r[regola + ' ' + g + ' ' + h] = window.U6.Agenda.voce(p.agenda, h, g, regola);
  out[p.id] = r;
}
process.stdout.write(JSON.stringify(out));
